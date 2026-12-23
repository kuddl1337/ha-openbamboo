Bambu Open Network v0.5.4 (fork kuddl1337) supports ha-bambulab v3.0.1 and v3.0.2.

- ha-bambulab v3.0.2 moved to Paho's VERSION2 callbacks. The transport now passes connect and disconnect results in the form the installed ha-bambulab asks for.
- The upstream contract lists each reviewed ha-bambulab release, so either version can be installed and the update order does not matter.
- The signed transport and native runtime are unchanged.

Update this extension first, then ha-bambulab, and restart Home Assistant. Back up before updating ha-bambulab: v3.0.2 migrates the printer entry, and v3.0.1 cannot load it afterwards.
