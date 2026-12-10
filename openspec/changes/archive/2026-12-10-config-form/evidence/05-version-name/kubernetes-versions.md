# How Kubernetes names an API version

Looked up on 2026-12-10, for the owner's note: "what about starting with v1-alpha and beta versions?"

## The sources

1. The API change rules of Kubernetes: `https://raw.githubusercontent.com/kubernetes/community/master/contributors/devel/sig-architecture/api_changes.md`. Read word for word, the first 39878 characters.
2. The reference page of the Kubernetes API, section "API versioning": `https://kubernetes.io/docs/reference/using-api/`. The fetch tool gave this section only as a summary, so the lines from it below are not checked word for word.

## What they say

From the API change rules, word for word:

- "An API change is considered compatible if it: adds new functionality that is not required for correct behavior (e.g., does not add a new required field)".
- "It is generally allowed to add new fields without changing the API version". The example adds a field `Width` and keeps the comment "Still API v6."
- "You can not simply remove `Param string` and add `Params []string` (without creating a whole new API version)".
- "Breaking compatibility of a beta or stable API version, such as v1, is unacceptable."

From the reference page, as a summary:

- Alpha: the version name holds `alpha`, as in `v1alpha1`. Support may be dropped at any time without notice, and the API may change in ways that break, without notice.
- Beta: the version name holds `beta`, as in `v2beta3`. The form may change in ways that break in a later beta or stable version, and then migration instructions are provided.
- Stable: the version name is `vX`, where `X` is a whole number.

## What follows for the version of `i2c.yaml`

- A Kubernetes version name is the version of a schema. A new optional field keeps the name. Only a form that breaks gets a new name.
- The owner chose a number that each change to what setup writes raises, also a change that breaks nothing: a new choice with a default, or a changed line in a copied example file.
- So one name cannot do both jobs and keep its Kubernetes meaning. Either the number counts every raise and carries no stage word, or the file holds two keys: a name for the form, and a number for what setup wrote.
