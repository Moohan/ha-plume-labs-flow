# Plume Labs Flow 2 for Home Assistant

This is an early prototype for receiving Flow 2 air-quality measurements over local Bluetooth. The integration is not release-ready and has not been verified against physical hardware.

The integration targets Bluetooth discovery and sensor entities for PM1, PM2.5, PM10, NO₂, VOC, temperature, humidity and battery. [FlowBT](https://github.com/Moohan/flow-bt) is the standalone data-access project; Home Assistant discovery and entity behaviour are specific to this repository.

## Validation plan

1. Establish one supported Home Assistant baseline and pin its test environment. Test configuration, setup, unload and sensor registration against mocked Bluetooth before claiming compatibility.
2. Verify that missing and stale readings do not appear as valid current measurements. Exercise disconnect, reconnect, competing Bluetooth connections and history handling with mocked protocol responses.
3. Validate on a Flow 2 in a test Home Assistant instance. Check discovery, reading units, reconnection and clean unload; compare samples against the standalone client without running both clients against the device at once.
4. Resolve licensing and packaging, document installation and known device limitations, and publish only after the above checks pass. Decide whether to replace the vendored protocol copy with a versioned FlowBT dependency after the standalone API is stable.

Do not use the prototype for health or safety alerts or rely on these sensors for unattended control.
