// probe pide una URL y termina con 0 si responde 200, o con 1 si no.
package main

import (
	"fmt"
	"net/http"
	"os"
	"time"
)

var version = "dev"

func main() {
	if len(os.Args) != 2 {
		fmt.Fprintln(os.Stderr, "uso: probe URL")
		os.Exit(2)
	}
	client := http.Client{Timeout: 3 * time.Second}
	res, err := client.Get(os.Args[1])
	if err != nil {
		fmt.Println("probe", version, "FALLO", err)
		os.Exit(1)
	}
	defer res.Body.Close()
	if res.StatusCode != http.StatusOK {
		fmt.Println("probe", version, "FALLO", res.Status)
		os.Exit(1)
	}
	fmt.Println("probe", version, "OK", res.Status)
}
