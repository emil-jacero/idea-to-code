// Command ui runs the management UI of the hosted platform in the hub pod. Every setting is a
// flag with an environment default, so the hub manifest holds them as literal values.
package main

import (
	"context"
	"crypto/tls"
	"crypto/x509"
	"flag"
	"fmt"
	"log/slog"
	"net/http"
	"os"
	"strconv"
	"strings"
	"time"

	ateapi "go.ate.dev/substrate/api/ateapi/v1"
	"google.golang.org/grpc"
	"google.golang.org/grpc/credentials"

	"github.com/emil-jacero/idea-to-code/platform/ui"
)

// tokenFile sends the projected ServiceAccount token as a bearer token. The kubelet renews the
// file, so each call reads it again.
type tokenFile string

func (t tokenFile) GetRequestMetadata(context.Context, ...string) (map[string]string, error) {
	data, err := os.ReadFile(string(t))
	if err != nil {
		return nil, fmt.Errorf("read the Substrate token: %w", err)
	}
	return map[string]string{"authorization": "Bearer " + strings.TrimSpace(string(data))}, nil
}

func (tokenFile) RequireTransportSecurity() bool { return true }

func env(name, fallback string) string {
	if value := os.Getenv(name); value != "" {
		return value
	}
	return fallback
}

func caPool(path string) (*x509.CertPool, error) {
	pem, err := os.ReadFile(path)
	if err != nil {
		return nil, err
	}
	pool := x509.NewCertPool()
	if !pool.AppendCertsFromPEM(pem) {
		return nil, fmt.Errorf("%s holds no certificate", path)
	}
	return pool, nil
}

func run() error {
	port, _ := strconv.Atoi(env("UI_PORT", "8080"))
	atespace := flag.String("atespace", env("UI_ATESPACE", ""), "the Substrate atespace of the install")
	tmpl := flag.String("template", env("UI_TEMPLATE", "i2c-sandbox"), "the actor template of the sandboxes")
	controlAddr := flag.String("control-addr", env("UI_CONTROL_ADDR", "api.ate-system.svc:443"), "Substrate's Control API")
	controlCA := flag.String("control-ca", env("UI_CONTROL_CA", "/var/run/ate/ca.crt"), "the CA of Substrate's Control API")
	controlToken := flag.String("control-token", env("UI_CONTROL_TOKEN", "/var/run/ate/token"), "the projected ServiceAccount token")
	routerURL := flag.String("router-url", env("UI_ROUTER_URL", "https://atenet-router.ate-system.svc:8443"), "atenet-router")
	routerCA := flag.String("router-ca", env("UI_ROUTER_CA", "/var/run/ate/ca.crt"), "the CA of atenet-router")
	routerBundle := flag.String("router-bundle", env("UI_ROUTER_BUNDLE", "/var/run/ate/credential-bundle.pem"), "the router-client bundle: the key and the certificate chain")
	egress := flag.String("egress-policy", env("UI_EGRESS_POLICY", ""), "the JSON file of the egress policy of each sandbox")
	plannotator := flag.String("plannotator", env("UI_PLANNOTATOR", "plannotator"), "the plannotator command of the hub Inbox")
	secrets := flag.String("secrets-dir", env("UI_SECRETS_DIR", "/run/secrets/i2c"), "the folder of the install's Kubernetes Secrets")
	tailnet := flag.String("tailnet", env("UI_TAILNET", ""), "the DNS name of the owner's tailnet, such as example.ts.net")
	inboxURL := flag.String("inbox-url", env("UI_INBOX_URL", ""), "the address of the hub Inbox on the tailnet")
	listen := flag.Int("port", port, "the loopback port of the UI")
	flag.Parse()

	pool, err := caPool(*controlCA)
	if err != nil {
		return fmt.Errorf("the CA of the Control API: %w", err)
	}
	conn, err := grpc.NewClient(*controlAddr,
		grpc.WithTransportCredentials(credentials.NewTLS(&tls.Config{RootCAs: pool, ServerName: "api.ate-system.svc"})),
		grpc.WithPerRPCCredentials(tokenFile(*controlToken)))
	if err != nil {
		return err
	}
	defer conn.Close()

	routerPool, err := caPool(*routerCA)
	if err != nil {
		return fmt.Errorf("the CA of the router: %w", err)
	}
	cert, err := tls.LoadX509KeyPair(*routerBundle, *routerBundle)
	if err != nil {
		return fmt.Errorf("the router-client bundle: %w", err)
	}
	routerClient := &http.Client{
		Timeout:   30 * time.Second,
		Transport: &http.Transport{TLSClientConfig: &tls.Config{RootCAs: routerPool, Certificates: []tls.Certificate{cert}}},
	}

	handler, err := ui.New(ui.Config{
		Atespace:     *atespace,
		Template:     *tmpl,
		Control:      ateapi.NewControlClient(conn),
		RouterURL:    *routerURL,
		RouterClient: routerClient,
		Plannotator:  *plannotator,
		SecretsDir:   *secrets,
		Tailnet:      *tailnet,
		InboxURL:     *inboxURL,

		EgressPolicyFile: *egress,
	})
	if err != nil {
		return err
	}
	lis, err := ui.Listen(*listen)
	if err != nil {
		return err
	}
	slog.Info("the management UI listens", "address", lis.Addr().String())
	srv := &http.Server{Handler: handler, ReadHeaderTimeout: 10 * time.Second}
	return srv.Serve(lis)
}

func main() {
	if err := run(); err != nil {
		slog.Error("the management UI stopped", "error", err.Error())
		os.Exit(1)
	}
}
