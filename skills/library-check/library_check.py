"""The library check script: it fetches the public facts of a library and writes the library
sheet.

Run it by its path:
python3 skills/library-check/library_check.py --system <system> --name <name> [--version <version>]
    --out <folder> [--answers <folder>] [--today <YYYY-MM-DD>]
It writes `sheet.md`, `facts.json` and the folder `answers/` into the folder of `--out`.
With `--answers <folder>` it calls no service and reads each answer from that folder.
Exit codes: 0 the sheet is written, 1 the library or its version was not found, 2 a wrong call
(no sheet is written), 3 a service gave no answer.
Needs python3 only.
"""

import argparse
import calendar
import http.client
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

SYSTEMS = ("cargo", "go", "maven", "npm", "nuget", "pypi", "rubygems")
REGISTRIES = {"pypi": "PyPI", "npm": "npm", "go": "Go module proxy"}  # systems with a registry read
DEPENDENCIES = ("cargo", "maven", "npm", "pypi")  # systems whose dependencies deps.dev gives
OSV_ECOSYSTEMS = {"cargo": "crates.io", "go": "Go", "maven": "Maven", "npm": "npm",
                  "nuget": "NuGet", "pypi": "PyPI", "rubygems": "RubyGems"}
DEPSDEV = "deps.dev"
OSV = "OSV"
CLIENT_NAME = "library-check"  # the only name that a request holds besides the library
TIMEOUT = 20  # seconds that a call waits
MAX_CALLS = 8  # calls of one check
OLD_MONTHS = 12
GUIDE = "Concise Guide for Evaluating Open Source Software, OpenSSF"
UNKNOWN = "unknown"
GROUPS = (
    ("Real and the one meant", ("Registry", "Source repository", "First release", "Look-alike name")),
    ("Maintained", ("Last release", "Release of this version", "Maintainers", "Withdrawn or deprecated")),
    ("Safe", ("Known vulnerabilities", "Scorecard", "Security policy")),
    ("Comes with it", ("Licence", "Direct dependencies", "All dependencies", "Install scripts")),
    ("Used by others", ("Stars", "Forks")),
)
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}")
REPO_HOSTS = re.compile(r"(github\.com|gitlab\.com|bitbucket\.org)[/:]([^/\s]+)/([^/\s#?]+)")


def get(data, *path):
    """The value at a path of keys and indexes, or None where the path breaks."""
    for key in path:
        if isinstance(data, dict):
            data = data.get(key)
        elif isinstance(data, list) and isinstance(key, int) and -len(data) <= key < len(data):
            data = data[key]
        else:
            return None
        if data is None:
            return None
    return data


def day(text):
    """The `YYYY-MM-DD` of a timestamp, or None."""
    return text[:10] if isinstance(text, str) and DATE.match(text) else None


def quote(text, safe=""):
    return urllib.parse.quote(text, safe=safe)


def go_escape(text):
    """The form of a module path or version in the address of the Go module proxy."""
    return quote(re.sub(r"[A-Z]", lambda m: "!" + m.group(0).lower(), text), "/")


def repo_id(url):
    """`host/owner/repo` of the address of a source repository, or None."""
    m = REPO_HOSTS.search(url) if isinstance(url, str) else None
    if not m:
        return None
    repo = re.sub(r"\.git$", "", m.group(3))
    return "%s/%s/%s" % (m.group(1), m.group(2), repo)


def repo_url(url):
    """The address of a source repository as a plain https address."""
    url = re.sub(r"^git\+", "", url.strip())
    url = re.sub(r"^(git|ssh)://(git@)?", "https://", url)
    url = re.sub(r"^git@([^:]+):", r"https://\1/", url)
    return re.sub(r"(\.git)?(#.*)?$", "", url)


def months_before(late, months):
    """The day `months` whole months before the day `late`; a day that month lacks becomes its last day."""
    year, month = divmod(late.year * 12 + late.month - 1 - months, 12)
    return date(year, month + 1, min(late.day, calendar.monthrange(year, month + 1)[1]))


def months_between(early, late):
    """Whole months from the day `early` to the day `late`."""
    months = (late.year - early.year) * 12 + late.month - early.month
    return months - 1 if late.day < early.day else months


class Answer:
    """The answer of one call. A status of None is no answer."""

    def __init__(self, status, body):
        self.status = status
        self.body = body
        self.data = None
        if status == 200:
            try:
                self.data = json.loads(body)
            except ValueError:
                pass

    @property
    def kind(self):
        """`ok`, `missing` (a not found) or `silent` (no answer, or an error that is no not found)."""
        if self.status in (404, 410):
            return "missing"
        return "ok" if self.data is not None else "silent"


class Caller:
    """Makes the calls of one check: live, or from a folder of saved answers."""

    def __init__(self, out, replay):
        self.saved = out / "answers"
        self.replay = replay
        self.count = 0

    def call(self, filename, url, request=None):
        self.count += 1
        if self.count > MAX_CALLS:
            raise RuntimeError("a check makes at most %d calls" % MAX_CALLS)
        answer = self.read(filename, url, request) if self.replay else self.fetch(url, request)
        if answer.status is not None:
            self.save(filename, url, request, answer)
        return answer

    def read(self, filename, url, request):
        """A saved answer counts only when its address and its sent text equal this call."""
        try:
            saved = json.loads((self.replay / filename).read_text(encoding="utf-8"))
            if saved["url"] != url or saved["request"] != request:
                return Answer(None, "")
            return Answer(int(saved["status"]), str(saved["body"]))
        except (OSError, ValueError, KeyError, TypeError):
            return Answer(None, "")

    def fetch(self, url, request):
        headers = {"User-Agent": CLIENT_NAME, "Accept": "application/json"}
        data = None
        if request is not None:
            data = request.encode("utf-8")
            headers["Content-Type"] = "application/json"
        try:
            req = urllib.request.Request(url, data=data, headers=headers)
            with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
                return Answer(resp.status, resp.read().decode("utf-8", errors="replace"))
        except urllib.error.HTTPError as err:
            try:
                body = err.read().decode("utf-8", errors="replace")
            except (OSError, http.client.HTTPException):
                body = ""
            return Answer(err.code, body)
        except (OSError, ValueError, http.client.HTTPException):
            return Answer(None, "")

    def save(self, filename, url, request, answer):
        self.saved.mkdir(parents=True, exist_ok=True)
        record = {"url": url, "request": request, "status": answer.status, "body": answer.body}
        (self.saved / filename).write_text(json.dumps(record, ensure_ascii=False) + "\n", encoding="utf-8")


NOT_READ = object()  # what a package system that the script does not read gives for a fact


class Reading:
    """How to read each fact from the saved answers of the registry of one package system.
    This base is the system with no registry read: it gives no fact."""

    def repository(self, check):
        """The address of the source repository that the registry names, or None."""
        return None

    def version_repository(self, check):
        """The address of the source repository that the answer for the version names, or None.
        It comes before the address of the deps.dev source."""
        return None

    def release_dates(self, check):
        """(first, last, this version) day of release from the registry, each None where it gives none."""
        return None, None, None

    def licence(self, check):
        """The licence that the registry names for the version, or None."""
        return None

    def licence_read(self, check):
        """Whether the registry was read for the licence: a none-declared answer holds only then."""
        return True

    def withdrawn(self, check):
        """(reasons, answered): the reasons the publisher withdrew the version, and whether the registry answered."""
        return [], False

    def maintainers(self, check):
        """The list of maintainers (None when the answer holds none), or NOT_READ."""
        return NOT_READ

    def install_scripts(self, check):
        """The record of this version in the registry (None when it holds none), or NOT_READ."""
        return NOT_READ


class PypiReading(Reading):
    def licence_read(self, check):
        return check.registry_answered()

    def repository(self, check):
        urls = get(check.data("reg_pkg"), "info", "project_urls") or {}
        return next((u for u in urls.values() if repo_id(u)), None)

    def release_dates(self, check):
        per_version = {}
        for version, files in (get(check.data("reg_pkg"), "releases") or {}).items():
            days = [day(f.get("upload_time_iso_8601")) for f in files if not f.get("yanked")]
            days = [d for d in days if d]
            if days:
                per_version[version] = min(days)
        first, last = min(per_version.values(), default=None), max(per_version.values(), default=None)
        files = [day(f.get("upload_time_iso_8601")) for f in get(check.data("reg_ver"), "urls") or []]
        return first, last, min([d for d in files if d], default=None) or per_version.get(check.version)

    def licence(self, check):
        info = get(check.data("reg_pkg"), "info") or {}
        classifiers = [c.split(" :: ")[-1] for c in info.get("classifiers") or []
                       if c.startswith("License :: ")]
        text = info.get("license")
        if isinstance(text, str) and 0 < len(text) <= 80 and "\n" not in text:
            classifiers.append(text)
        return info.get("license_expression") or (classifiers[0] if classifiers else None)

    def withdrawn(self, check):
        info = get(check.data("reg_ver"), "info")
        if info is None:
            return [], False
        return ([info.get("yanked_reason") or "yanked, no reason given"] if info.get("yanked") else []), True


class NpmReading(Reading):
    def licence_read(self, check):
        return check.registry_answered()

    def repository(self, check):
        repository = get(check.data("reg_pkg"), "repository")
        return repository.get("url") if isinstance(repository, dict) else repository

    def release_dates(self, check):
        times = {v: day(t) for v, t in (get(check.data("reg_pkg"), "time") or {}).items()
                 if v not in ("created", "modified")}
        times = {v: d for v, d in times.items() if d}
        return (min(times.values(), default=None), max(times.values(), default=None),
                times.get(check.version))

    def licence(self, check):
        package = check.data("reg_pkg") or {}
        node = get(package, "versions", check.version or "") or {}
        for value in (node.get("license"), node.get("licenses"), package.get("license")):
            value = value[0] if isinstance(value, list) and value else value
            value = value.get("type") if isinstance(value, dict) else value
            if isinstance(value, str) and value:
                return value
        return None

    def withdrawn(self, check):
        node = self.install_scripts(check)  # the record of this version
        if node is None:
            return [], False
        return ([str(node["deprecated"])] if node.get("deprecated") else []), True

    def maintainers(self, check):
        return get(check.data("reg_pkg"), "maintainers")

    def install_scripts(self, check):
        return get(check.data("reg_pkg"), "versions", check.version or "")


class GoReading(Reading):
    def repository(self, check):
        return get(check.data("reg_ver"), "Origin", "URL")

    def version_repository(self, check):
        return self.repository(check)

    def release_dates(self, check):
        return None, day(get(check.data("reg_pkg"), "Time")), day(get(check.data("reg_ver"), "Time"))


READINGS = {"pypi": PypiReading(), "npm": NpmReading(), "go": GoReading()}


class Check:
    """The calls of one check and what they gave."""

    def __init__(self, system, name, version, caller):
        self.system = system
        self.name = name
        self.version = version
        self.taken = version is None
        self.taken_from = None
        self.caller = caller
        self.reading = READINGS.get(system, Reading())
        self.answers = {}
        self.not_found = []  # (service, what it does not know)
        self.silent = []  # services that gave no answer
        self.depsdev_unknown = None  # what deps.dev does not know, where it is not a decider

    def ask(self, key, service, filename, url, request=None):
        answer = self.caller.call(filename, url, request)
        self.answers[key] = answer
        self.note_silent(service, answer.kind == "silent")
        return answer

    def note_silent(self, service, gave_none):
        """Record a service that gave no answer, once."""
        if gave_none and service not in self.silent:
            self.silent.append(service)

    def data(self, key):
        answer = self.answers.get(key)
        return answer.data if answer is not None and answer.kind == "ok" else None

    def missing(self, service, what):
        self.not_found.append((service, what))

    def take(self, version, service):
        if isinstance(version, str) and version:
            self.version = version
            self.taken_from = service

    def with_version(self):
        return "%s %s" % (self.name, self.version)

    def run(self):
        registry = {"pypi": self.pypi, "npm": self.npm, "go": self.go}.get(self.system)
        if registry:
            registry()
        if not self.not_found:
            self.depsdev()
        if not self.not_found:
            self.osv()

    def pypi(self):
        service = REGISTRIES["pypi"]
        base = "https://pypi.org/pypi/" + quote(self.name)
        package = self.ask("reg_pkg", service, "registry-package.json", base + "/json")
        if package.kind == "missing":
            return self.missing(service, self.name)
        if package.kind == "ok" and self.version is None:
            self.take(get(package.data, "info", "version"), service)
        if self.version is not None:
            found = self.ask("reg_ver", service, "registry-version.json",
                             "%s/%s/json" % (base, quote(self.version)))
            if found.kind == "missing":
                self.missing(service, self.with_version())

    def npm(self):
        service = REGISTRIES["npm"]
        package = self.ask("reg_pkg", service, "registry-package.json",
                           "https://registry.npmjs.org/" + quote(self.name, "@"))
        if package.kind == "missing":
            return self.missing(service, self.name)
        if package.kind == "ok":
            if self.version is None:
                self.take(get(package.data, "dist-tags", "latest"), service)
            if self.version is not None and self.version not in (package.data.get("versions") or {}):
                self.missing(service, self.with_version())

    def go(self):
        service = REGISTRIES["go"]
        base = "https://proxy.golang.org/" + go_escape(self.name)
        latest = self.ask("reg_pkg", service, "registry-package.json", base + "/@latest")
        if latest.kind == "missing":
            return self.missing(service, self.name)
        listed = self.caller.call("registry-list.json", base + "/@v/list")  # plain text, no JSON
        self.note_silent(service, listed.status != 200 and listed.status not in (404, 410))
        if self.version is None and latest.kind == "ok":
            self.take(latest.data.get("Version"), service)
        if self.version is not None:
            info = self.ask("reg_ver", service, "registry-version.json",
                            "%s/@v/%s.info" % (base, go_escape(self.version)))
            if info.kind == "missing":
                self.missing(service, self.with_version())

    def depsdev(self):
        decides = self.system not in REGISTRIES
        base = "https://api.deps.dev/v3/systems/%s/packages/%s" % (self.system, quote(self.name))
        package = self.ask("dd_pkg", DEPSDEV, "depsdev-package.json", base)
        if package.kind == "missing":
            if decides:
                return self.missing(DEPSDEV, self.name)
            self.depsdev_unknown = self.name
            return
        if package.kind == "ok" and self.version is None:
            for entry in package.data.get("versions") or []:
                if entry.get("isDefault"):
                    self.take(get(entry, "versionKey", "version"), DEPSDEV)
        if self.version is None:
            return
        path = "%s/versions/%s" % (base, quote(self.version))
        version = self.ask("dd_ver", DEPSDEV, "depsdev-version.json", path)
        if version.kind == "missing":
            if decides:
                return self.missing(DEPSDEV, self.with_version())
            self.depsdev_unknown = self.with_version()
            return
        if version.kind == "ok" and self.system in DEPENDENCIES:
            self.ask("dd_deps", DEPSDEV, "depsdev-dependencies.json", path + ":dependencies")
        project = self.project_id()
        if project:
            self.ask("dd_proj", DEPSDEV, "depsdev-project.json",
                     "https://api.deps.dev/v3/projects/" + quote(project))

    def project_id(self):
        """The source repository: deps.dev names it for the version, else the registry does."""
        for related in get(self.data("dd_ver"), "relatedProjects") or []:
            if related.get("relationType") == "SOURCE_REPO":
                return get(related, "projectKey", "id")
        url = self.registry_repository()
        return repo_id(url) if url else None

    def registry_repository(self):
        return self.reading.repository(self)

    def osv(self):
        if self.version is None:
            return
        request = json.dumps({"package": {"name": self.name, "ecosystem": OSV_ECOSYSTEMS[self.system]},
                              "version": self.version}, separators=(",", ":"), ensure_ascii=False)
        answer = self.ask("osv", OSV, "osv-query.json", "https://api.osv.dev/v1/query", request)
        if answer.kind == "missing":  # OSV never decides: an error of any kind is no answer
            self.silent.append(OSV)

    # The facts of the sheet.

    def release_dates(self):
        """(first, last, this version) day of release, each None where no service gave it."""
        first, last, this = self.reading.release_dates(self)
        published = [day(v.get("publishedAt")) for v in get(self.data("dd_pkg"), "versions") or []]
        published = [d for d in published if d]
        return (first or min(published, default=None), last or max(published, default=None),
                this or day(get(self.data("dd_ver"), "publishedAt")))

    def registry_answered(self):
        answer = self.answers.get("reg_pkg")
        return answer is not None and answer.kind == "ok"

    def registry_licence(self):
        """The licence that the registry names for the version, or None."""
        return self.reading.licence(self)

    def licence(self):
        """(value, flag source): a licence, none declared, or unknown."""
        declared = list(get(self.data("dd_ver"), "licenses") or []) or [self.registry_licence()]
        declared = [d for d in declared if d]
        if declared:
            return ", ".join(declared), None
        registry_read = self.reading.licence_read(self)
        if self.data("dd_ver") is not None and registry_read:
            return "none declared", "a library that declares no licence"
        return UNKNOWN, None

    def withdrawn(self):
        """(value, flag source): the reason where the publisher withdrew the version."""
        reasons, answered = self.reading.withdrawn(self)
        dd = self.data("dd_ver")
        if dd is not None:
            answered = True
            if dd.get("isDeprecated") and not reasons:
                reasons.append(dd.get("deprecatedReason") or "deprecated, no reason given")
        if reasons:
            return "yes, " + reasons[0], "the publisher withdrew or deprecated this version"
        return ("no", None) if answered else (UNKNOWN, None)

    def facts(self, today):
        """Rows of (group, fact, value, flag source) for the sheet."""
        rows = {}
        service = REGISTRIES.get(self.system)
        if service is None:
            registry = "not read: the script reads the registry of pypi, npm and go only"
        elif self.registry_answered() or self.data("reg_ver") is not None:
            registry = {"pypi": "PyPI, https://pypi.org/project/%s/",
                        "npm": "npm, https://www.npmjs.com/package/%s",
                        "go": "Go module proxy, https://pkg.go.dev/%s"}[self.system] % self.name
        else:
            registry = UNKNOWN
        rows["Registry"] = (registry, None)
        source = get(self.data("dd_ver"), "links")
        source = next((l.get("url") for l in source or [] if l.get("label") == "SOURCE_REPO"), None)
        source = self.reading.version_repository(self) or source \
            or self.registry_repository()
        rows["Source repository"] = (repo_url(source) if source else UNKNOWN, None)
        first, last, this = self.release_dates()
        rows["First release"] = (first or UNKNOWN, None)
        flag = None
        value = last or UNKNOWN
        if last:
            if date.fromisoformat(last) < months_before(today, OLD_MONTHS):
                value = "%s, %d months before the check" % (last, months_between(date.fromisoformat(last), today))
                flag = "%s: a release within %d months" % (GUIDE, OLD_MONTHS)
        rows["Last release"] = (value, flag)
        rows["Release of this version"] = (this or UNKNOWN, None)
        rows["Maintainers"] = self.maintainers()
        rows["Withdrawn or deprecated"] = self.withdrawn()
        rows["Known vulnerabilities"] = self.vulnerabilities()
        rows["Scorecard"], rows["Security policy"] = self.scorecard()
        rows["Licence"] = self.licence()
        rows["Direct dependencies"], rows["All dependencies"] = self.dependencies()
        rows["Install scripts"] = self.install_scripts()
        project = self.data("dd_proj") or {}
        for fact, key in (("Stars", "starsCount"), ("Forks", "forksCount")):
            rows[fact] = (str(project[key]) if key in project else UNKNOWN, None)
        rows["Look-alike name"] = ("for the reader", None)
        return [(group, fact) + rows[fact] for group, names in GROUPS for fact in names]

    def maintainers(self):
        names = self.reading.maintainers(self)
        if names is NOT_READ:
            return "not read: the script reads the maintainers from npm only", None
        if not isinstance(names, list):
            return UNKNOWN, None
        if len(names) == 1:
            return "1, named by npm", "%s: more than one maintainer" % GUIDE
        return "%d, named by npm" % len(names), None

    def vulnerabilities(self):
        osv = self.data("osv")
        if osv is None:
            return UNKNOWN, None
        ids = [v.get("id") for v in osv.get("vulns") or [] if v.get("id")]
        if not ids:
            return "none known to OSV", None
        return "%d: %s" % (len(ids), ", ".join(ids)), "OSV names each for this version"

    def scorecard(self):
        card = get(self.data("dd_proj"), "scorecard")
        score = get(card, "overallScore")
        overall = "%s of 10, run on %s" % (score, day(card.get("date")) or "an unknown day") \
            if score is not None else UNKNOWN
        policy = next((c for c in (card or {}).get("checks") or [] if c.get("name") == "Security-Policy"), None)
        if policy is None or policy.get("score", -1) < 0:
            return (overall, None), (UNKNOWN, None)
        found = "found" if policy["score"] > 0 else "none found"
        return (overall, None), ("%s, scorecard check %s of 10" % (found, policy["score"]), None)

    def dependencies(self):
        if self.system not in DEPENDENCIES:
            note = "not read: deps.dev gives the dependencies of cargo, maven, npm and pypi only"
            return (note, None), (note, None)
        deps = self.data("dd_deps")
        if deps is None or deps.get("error"):
            return (UNKNOWN, None), (UNKNOWN, None)
        nodes = deps.get("nodes") or []
        direct = sum(1 for n in nodes if n.get("relation") == "DIRECT")
        indirect = sum(1 for n in nodes if n.get("relation") == "INDIRECT")
        return (str(direct), None), (str(direct + indirect), None)

    def install_scripts(self):
        node = self.reading.install_scripts(self)
        if node is NOT_READ:
            return "not read: the script reads the install scripts from npm only", None
        if node is None:
            return UNKNOWN, None
        scripts = [s for s in ("preinstall", "install", "postinstall") if s in (node.get("scripts") or {})]
        return ("yes: " + ", ".join(scripts)) if scripts else "none", None

    def exit_code(self):
        if self.not_found:
            return 1
        return 3 if self.silent else 0


def render(check, today, rows):
    """The text of `sheet.md`."""
    title = "# Library sheet: %s %s %s" % (check.system, check.name, check.version or UNKNOWN)
    lines = [title, ""]
    if check.not_found:
        service, what = check.not_found[0]
        lines += ["NOT FOUND: %s does not know %s" % (service, what), ""]
    version = check.version or UNKNOWN
    if check.taken and check.version:
        version += " (the latest version, which the script took from %s because the call named none)" \
            % check.taken_from
    lines += ["System: " + check.system, "Name: " + check.name, "Version: " + version,
              "Checked: " + today.isoformat()]
    if check.depsdev_unknown:
        lines += ["", "%s does not know %s: each fact of %s reads %s." %
                  (DEPSDEV, check.depsdev_unknown, DEPSDEV, UNKNOWN)]
    if check.silent:
        lines += ["", "No answer from %s: each fact of such a service reads %s." %
                  (", ".join(check.silent), UNKNOWN)]
    group = None
    for name, fact, value, flag in rows:
        if name != group:
            group = name
            lines += ["", "## " + name]
        lines.append("- %s%s: %s%s" % ("FLAG " if flag else "", fact, value, " (%s)" % flag if flag else ""))
    return "\n".join(lines) + "\n"


def day_arg(text):
    try:
        return date.fromisoformat(text)
    except ValueError:
        raise argparse.ArgumentTypeError("a day as YYYY-MM-DD, not %r" % text)


def parse(argv):
    parser = argparse.ArgumentParser(
        prog="library_check.py",
        description="Fetch the public facts of a library and write the library sheet.",
        epilog="Exit codes: 0 sheet written, 1 not found, 2 wrong call, 3 a service gave no answer.")
    parser.add_argument("--system", required=True, choices=SYSTEMS, help="the package system")
    parser.add_argument("--name", required=True, help="the name as the registry writes it; for go the "
                        "module path, for maven group:artifact")
    parser.add_argument("--version", help="the version; with none the script takes the latest")
    parser.add_argument("--out", required=True, type=Path, help="the folder of the result")
    parser.add_argument("--answers", type=Path, help="a folder of saved answers: no service is called")
    parser.add_argument("--today", type=day_arg, default=None, help="the day of the check, YYYY-MM-DD")
    args = parser.parse_args(argv)
    if not args.name.strip() or (args.version is not None and not args.version.strip()):
        parser.error("--name and --version must not be empty")
    if args.system == "maven" and ":" not in args.name:
        parser.error("a maven name is the group and the artifact with a colon between them")
    if args.answers is not None and not args.answers.is_dir():
        parser.error("--answers is not a folder: %s" % args.answers)
    return args


def run_cli(argv=None):
    args = parse(sys.argv[1:] if argv is None else argv)
    today = args.today or date.today()
    try:
        args.out.mkdir(parents=True, exist_ok=True)
    except OSError as err:
        sys.stderr.write("library_check.py: error: --out is not a usable folder: %s\n" % err)
        return 2
    check = Check(args.system, args.name, args.version, Caller(args.out, args.answers))
    check.run()
    found = not check.not_found
    rows = check.facts(today) if found else []
    (args.out / "sheet.md").write_text(render(check, today, rows), encoding="utf-8")
    record = {
        "system": check.system, "name": check.name, "version": check.version,
        "version_taken": check.taken, "checked": today.isoformat(), "found": found,
        "not_found_in": [service for service, _ in check.not_found],
        "unknown_services": check.silent,
        "facts": {fact: value for _, fact, value, _ in rows},
        "flags": [{"fact": fact, "value": value, "source": flag} for _, fact, value, flag in rows if flag],
    }
    (args.out / "facts.json").write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n",
                                         encoding="utf-8")
    return check.exit_code()


if __name__ == "__main__":
    sys.exit(run_cli())
