Bambu Open Network v0.5.3 (fork kuddl1337) supports ha-bambulab v3.0.1.

Only the reviewed upstream contract changed; the signed transport and native runtime are unchanged.

- BambuClient.connect: upstream now also sets `client.on_connect_fail`; the Open Bamboo client accepts the assignment.
- BambuClient.try_connection: socket timeouts return -1 instead of an errno.
- PrintFun.mqtt_signature_required: unchanged.

Requires ha-bambulab v3.0.1. Update in HACS and restart Home Assistant.
