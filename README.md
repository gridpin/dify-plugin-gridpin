# GridPin for Dify

Geocoding tools for Dify agents and workflows, answered by a GridPin server that you run yourself. GridPin answers
from one data file per country. Files exist for Australia, Belgium, Brazil, Canada, Czechia, France, Germany, Italy,
Mexico, the Netherlands, New Zealand, Poland, Serbia, Spain and the United States; an address or a point anywhere
else gets "no address found".

This plugin is for self-hosted Dify. On Dify Cloud it works only with a GridPin server that Dify Cloud can reach over
the internet.

Source: <https://github.com/gridpin/dify-plugin-gridpin>

## Tools

- **Geocode an address**: an address such as `Terazije 26, Beograd` becomes a latitude and longitude with the matched
  street, house number, postcode, place and region.
- **Address of a point**: a latitude and longitude become the nearest address.

Each tool returns one line of text and a JSON object. `precision` says what the point is (`house`, `street`, `city`
and so on); `weak: true` marks a guess that should be checked.

## Start a server

```sh
pip install gridpin
gridpin serve "$(gridpin-fetch rs)" --host 0.0.0.0 --port 8080
```

or with Docker (the tag is the country: `au be br ca cz de es fr it mx nl nz pl rs us`; the image is linux/amd64):

```sh
docker run -p 8080:8080 ghcr.io/gridpin/gridpin:rs
```

No API key is needed. Guides: <https://gridpin.dev/docs>.

## Set up the plugin

1. Install **GridPin** from the Marketplace.
2. In **Tools → GridPin → Authorize**, set **GridPin server URL** to the address the Dify plugin runtime uses to reach
   the server, for example `http://gridpin:8080` when the server runs in the Docker network of Dify, or
   `http://host.docker.internal:8080` when it runs on the host. Dify checks the address by calling `/health` on it.
3. Add **Geocode an address** or **Address of a point** to an agent or a workflow.

If the server is not running, a call fails with "GridPin server not reachable at …".

## Privacy

The plugin sends the addresses and points it is given only to the server URL you set, and stores nothing. See
[PRIVACY.md](PRIVACY.md).

Questions: contact@gridpin.dev
