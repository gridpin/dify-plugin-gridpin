# Privacy policy of the GridPin plugin for Dify

**What the plugin receives.** The addresses (Geocode an address) and the latitude and longitude (Address of a point)
that an agent or a workflow passes to its tools. Addresses and coordinates can be personal data: they can locate a
person's home or position.

**Where it sends them.** Only to the GridPin server URL that you enter in the plugin settings, over HTTP or HTTPS as
that URL says. GridPin is a server that you run yourself on your own machine or network. The plugin contacts no other
address: no GridPin service, no analytics, no third party.

**What it stores and logs.** Nothing. The plugin keeps no copy of requests or answers and writes no logs of its own.
The server URL is stored by Dify as the plugin's credential.

**What the GridPin server does.** The server answers from a data file on your machine. It keeps no record of requests
beyond running counters, and it does not contact the internet to answer. Whatever you put in front of it (a reverse
proxy, a log collector) is under your control.

**Contact.** contact@gridpin.dev
