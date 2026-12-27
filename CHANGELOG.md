# Changelog

## [1.7.0](https://github.com/AaronLionsheep/ShellyNGMQTT/compare/v1.6.2...v1.7.0) (2026-12-27)


### Features

* add LED color control for plugs ([#355](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/355)) ([b0f9ef8](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/b0f9ef836c00b57d874529bdcdd013cb0c939742))
* add NTP server to system settings ([#358](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/358)) ([3017c75](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/3017c75a8ce5787e599e9717f3369c1e638b846c))
* add plug LED and button settings ([#351](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/351)) ([26722fd](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/26722fd149645a609321c31962141296949c02d5))
* choose message type from a menu ([#356](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/356)) ([5299f61](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/5299f61417679a2015164550f18ed28c01920c85))
* **component:** add illuminance component ([#350](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/350)) ([dc9c962](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/dc9c9621a05e1cc45d3ce820bebe3dfa8fac06df))
* **device:** add Shelly Outdoor Plug S Gen3 ([3be841d](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/3be841dbbc82055d7fac09f40a69a79373ab9695))
* **device:** add Shelly Plug CN Gen3 ([3be841d](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/3be841dbbc82055d7fac09f40a69a79373ab9695))
* **device:** add Shelly Plug M Gen3 ([3be841d](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/3be841dbbc82055d7fac09f40a69a79373ab9695))
* **device:** add Shelly Plug PM Gen3 ([1910697](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/191069719011b2004cfbfd5127c739290f3ee132))
* **device:** add Shelly Plug S Gen3 ([3be841d](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/3be841dbbc82055d7fac09f40a69a79373ab9695))
* **device:** add Shelly Plug US Gen4 ([03c9c93](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/03c9c937059b7044221f86253c9866607af164e0))
* support Indigo's energy reset action ([#359](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/359)) ([6f0f716](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/6f0f7168122b5288a96fe82f86af5999bb7ea9df))


### Bug Fixes

* keep cover errors on partial status updates ([#423](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/423)) ([8eb2266](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/8eb226645b2edb99e5195bdbc2527acfbdc33839))
* let newly added Shelly H&T devices start and report temperature ([#374](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/374)) ([648bfbd](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/648bfbdf1f9bbcb102016749eab1cf417beead51))
* load Wi-Fi settings template on case-sensitive disks ([#434](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/434)) ([a93cf10](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/a93cf10d6c927579b2f7dd919496af2c408ea205))
* log an error when a firmware update action has no started device ([#426](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/426)) ([6143860](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/614386038b2e54c4fb42f2411f08b3fae4bbdebe))
* properly cleanup data structures when stopping device ([#417](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/417)) ([654818e](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/654818eba2c15cf35bc2f5f16b69bb03bca7f273))
* read and write Ethernet settings on Pro devices ([#422](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/422)) ([a2e0d26](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/a2e0d268075d896828f0c30f2999a4eee4772eb4))
* record the Ethernet IP address of Pro devices ([#421](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/421)) ([87cbc8b](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/87cbc8b19b567597542526ff1e9e4509bec80bba))
* remove Light power state that never updates ([#418](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/418)) ([a0d0e42](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/a0d0e42cd310530c6984a54194a0ff54f1b58583))
* require device and button for long double and triple push events ([#419](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/419)) ([0a2d460](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/0a2d460ff4721ee304729baabdff94a748dc90ff))
* write only the fields a partial status carries ([#420](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/420)) ([cafd52d](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/cafd52d6f5c9c0e083a3438a9097e20d8f3add92))


### Miscellaneous Chores

* **deps:** refresh pip-compile outputs ([#371](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/371)) ([ddf2549](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/ddf2549226905d5c041c2843aaba485927fd187f))
* **deps:** refresh pip-compile outputs ([#442](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/442)) ([a6994c1](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/a6994c13551fb3d13f61e6b7e264d77204b8f420))
* **deps:** update amannn/action-semantic-pull-request action to v6.1.5 ([#444](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/444)) ([e8fd040](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/e8fd040c512836043881020ff0433f1ec0ecab02))
* **deps:** update dependency habluetooth to v9 ([#429](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/429)) ([9d78ff7](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/9d78ff75dddc66a009dcae2ce1303fe3b3b66aa7))
* **deps:** update googleapis/release-please-action digest to 27f1e90 ([#440](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/440)) ([d44544e](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/d44544e390c2b8b3991f9001eb5e4a105ce41d3e))
* **deps:** update googleapis/release-please-action digest to 551209b ([#430](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/430)) ([f15dfcc](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/f15dfcc1d720d39a3400025542bae05f9357fc61))
* **deps:** update marocchino/sticky-pull-request-comment action to v4.0.2 ([#431](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/431)) ([898b49b](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/898b49b02597dbdf9b8bddbeb6007fd8c4df80a4))

## [1.6.2](https://github.com/AaronLionsheep/ShellyNGMQTT/compare/v1.6.1...v1.6.2) (2026-12-13)


### Bug Fixes

* keep the cover profile when reopening the device factory ([#365](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/365)) ([eb6c3c4](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/eb6c3c460de727f64eb74c62822e9efddb25feff))
* register Shelly 2 PM and Pro 2 PM inputs on separate ids ([#364](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/364)) ([690bb48](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/690bb48965ae2beb7167ca905f2206c69061bc42))


### Miscellaneous Chores

* Add the Shelly API Docs MCP server ([#347](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/347)) ([dfdc2f0](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/dfdc2f09fee38f60c935aaaa0ecd185c49087480))


### Docs

* Use correct Indigo Forum section link ([#366](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/366)) ([1a69bc2](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/1a69bc2098cc8bbb38e1d86deb3d8aa9ad6081e2))

## [1.6.1](https://github.com/AaronLionsheep/ShellyNGMQTT/compare/v1.6.0...v1.6.1) (2026-12-12)


### Bug Fixes

* hide BLU devices from firmware update device lists ([#337](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/337)) ([c4b229c](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/c4b229c594084aeec0f548bf68ff763fceda4c9b))
* warn when a Shelly's profile doesn't match its Indigo setup ([#338](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/338)) ([25557de](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/25557de33ecbf61d99c87203963126651faeb398))


### Miscellaneous Chores

* add explicit read-only permissions to code quality workflow ([#345](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/345)) ([51f50f0](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/51f50f01a27a9b7b6f5759f0d25025e72fed674d))
* **deps:** update dependency habluetooth to v7.3.0 ([#341](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/341)) ([f2aec32](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/f2aec32a40796777c029d7af7294024891db85d8))
* **deps:** update googleapis/release-please-action digest to 21a2b05 ([#339](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/339)) ([07e93ee](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/07e93eebc4a2b52e84a80bd8f4b8aae8592846c0))
* **deps:** update googleapis/release-please-action digest to 668c1de ([#340](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/340)) ([a725819](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/a7258196e0f18416e45191f44a468192ee991e6d))
* **deps:** update marocchino/sticky-pull-request-comment action to v4 ([#342](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/342)) ([6ec335d](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/6ec335d067e3417a31dd6a6d96edc19d958b3cae))


### Docs

* Update support URL in plugin bundle ([#335](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/335)) ([e094f8d](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/e094f8db7124a8d3702bce2f76e00de64a7f1847))

## [1.6.0](https://github.com/AaronLionsheep/ShellyNGMQTT/compare/v1.5.2...v1.6.0) (2026-12-07)


### Features

* **device:** add Shelly 1 Gen3 ([#219](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/219)) ([c1a0b96](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/c1a0b96e0dc518b4581b6c3bafb52247b0260d53))
* **device:** add Shelly 1 Gen4 ([#220](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/220)) ([c155a98](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/c155a98c1cadb3b581a30696508ead74c441a6e8))
* **device:** add Shelly 1 Mini Gen3 ([2fb5c96](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/2fb5c963dc70857b65a1c20fad0954e6bd36029d))
* **device:** add Shelly 1 Mini Gen4 ([2fb5c96](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/2fb5c963dc70857b65a1c20fad0954e6bd36029d))
* **device:** add Shelly 1L Gen3 ([f5846d1](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/f5846d159bcbef3776774877ad830b211c35eb06))
* **device:** add Shelly 1L Gen4 ([f5846d1](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/f5846d159bcbef3776774877ad830b211c35eb06))
* **device:** add Shelly 1PM Gen3 ([2fb5c96](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/2fb5c963dc70857b65a1c20fad0954e6bd36029d))
* **device:** add Shelly 1PM Gen4 ([2fb5c96](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/2fb5c963dc70857b65a1c20fad0954e6bd36029d))
* **device:** add Shelly 1PM Mini Gen3 ([2fb5c96](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/2fb5c963dc70857b65a1c20fad0954e6bd36029d))
* **device:** add Shelly 1PM Mini Gen4 ([2fb5c96](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/2fb5c963dc70857b65a1c20fad0954e6bd36029d))
* **device:** add Shelly 2L Gen3 ([de2f317](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/de2f3175acc6633c187e9fa2574cd0f4be76c322))
* **device:** add Shelly 2L Gen4 ([de2f317](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/de2f3175acc6633c187e9fa2574cd0f4be76c322))
* **device:** add Shelly 2PM Gen3 ([ba183cc](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/ba183cc37982d5cd0f9f88ef4e88a8a609fcda9c))
* **device:** add Shelly 2PM Gen4 ([ba183cc](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/ba183cc37982d5cd0f9f88ef4e88a8a609fcda9c))
* **device:** add Shelly Dimmer 0/1-10V PM Gen3 ([6df4da1](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/6df4da1d7fade154ba25ba3426e113da8b2c31bf))
* **device:** add Shelly Dimmer 0/1-10V PM Gen4 ([6df4da1](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/6df4da1d7fade154ba25ba3426e113da8b2c31bf))
* **device:** add Shelly Dimmer Gen3 ([6df4da1](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/6df4da1d7fade154ba25ba3426e113da8b2c31bf))
* **device:** add Shelly Dimmer Gen4 ([6df4da1](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/6df4da1d7fade154ba25ba3426e113da8b2c31bf))
* **device:** add Shelly Dimmer Gen4 US ([6df4da1](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/6df4da1d7fade154ba25ba3426e113da8b2c31bf))
* **device:** add Shelly H&T Gen3 ([d6ca224](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/d6ca2242524a28e38b678edd8cc04b67c268f1fb))
* **device:** add Shelly I4 Gen3 ([c5e1b01](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/c5e1b01282035fc37f677470dc52ab53fd2ffac1))
* **device:** add Shelly I4 Gen4 ([c5e1b01](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/c5e1b01282035fc37f677470dc52ab53fd2ffac1))
* **device:** add Shelly PM Mini Gen3 ([c6f4edb](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/c6f4edbdedd7f70ae4e439b9b81014da0324da47))
* **device:** add Shelly Shutter Gen3 ([b02f10f](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/b02f10f65dd252b279061b153a9fcb456347fe63))
* warn when the settings dialog is saved with unwritten changes ([#327](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/327)) ([dc12c88](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/dc12c88ea896bad0036e8ef43d08979f018a7e70))


### Bug Fixes

* drop the generation from Gen3 and Gen4 Shelly Model menu labels ([#328](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/328)) ([05f7939](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/05f7939051596e17f38c11b12d8ec6f702e75bf1))
* store accumEnergyTotal in kWh instead of Wh ([#331](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/331)) ([4dc57c0](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/4dc57c01f12f53fbcff92b5a6a574dda4a7daaca))


### Miscellaneous Chores

* **device:** verify Shelly BLU Door/Window ZB ([#334](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/334)) ([8f3e196](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/8f3e196b519e67df061b875febb1bc04a3f20735))


### Docs

* correct stale entries in Not Supported actions ([#329](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/329)) ([d057d6e](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/d057d6e342fe15c4a5a637973151947b4573ee33))

## [1.5.2](https://github.com/AaronLionsheep/ShellyNGMQTT/compare/v1.5.1...v1.5.2) (2026-12-06)


### Bug Fixes

* add Activate and Dim help to the light Input Mode ([#317](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/317)) ([21f4555](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/21f4555b1a0d45e61811196540030bc5d4febdb9))
* add cycle and activate to switch In Mode menu ([#295](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/295)) ([2e13f16](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/2e13f16d798991091e7a975595f6fe5a59fc8880))
* add dual_dim and toggle to light config menus ([#296](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/296)) ([d3b0aa8](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/d3b0aa85cf76de6641de12d155c3279044c159dd))
* add write configuration handlers for light, temperature, and humidity ([#308](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/308)) ([3381087](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/33810877da9fa1c98b2acb4e98a4bd3100b768fc))
* clear a Wi-Fi station's password when Open Network is ticked or its SSID is cleared ([#320](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/320)) ([3768c33](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/3768c33a272c95792face513929a5c328996604e))
* correct the switch Input ID help text ([#292](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/292)) ([bd3b29b](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/bd3b29b1cd6c7e54d97e3a3669ed836ce76191cc))
* don't send cover in_mode when no input is linked ([#293](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/293)) ([9a66fa8](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/9a66fa8e3b674984f0dd5686a256c5d28f34f787))
* highlight settings that can't be written in the settings dialog ([#323](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/323)) ([696fa47](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/696fa47614278122ba8894d1b994c072eea44b03))
* log when a configuration write succeeds or needs a restart, with the settings sent ([#323](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/323)) ([696fa47](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/696fa47614278122ba8894d1b994c072eea44b03))
* only send switch config keys the device reports ([#291](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/291)) ([5b95efe](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/5b95efee251a0fe60528a39c6f196de47ceb47b3))
* read and write the right keys in the System, H&T UI, and BLE dialogs ([#315](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/315)) ([fde4776](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/fde4776d4f6a968e53b6182a1665287adb285216))
* refuse number settings that aren't numbers instead of reporting them as written ([#323](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/323)) ([696fa47](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/696fa47614278122ba8894d1b994c072eea44b03))
* refuse Wi-Fi passwords the device would ignore ([#320](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/320)) ([3768c33](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/3768c33a272c95792face513929a5c328996604e))
* show dots in Wi-Fi password fields when the device has a password saved ([#320](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/320)) ([3768c33](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/3768c33a272c95792face513929a5c328996604e))
* use a valid default for switch and light Initial State ([#297](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/297)) ([6df5b63](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/6df5b6322cdeae451300694ed770d42e78353fe5))
* warn when settings are written before the config has been read ([#316](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/316)) ([84fa6a3](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/84fa6a3ef4da62f71201a013d7318a0f65c1bbe8))


### Miscellaneous Chores

* add device roadmap workflow ([#300](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/300)) ([e2752bf](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/e2752bf0362439d24280e2f4b024b685a5e2082a))
* **deps:** update astral-sh/setup-uv action to v10.4.2 ([#289](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/289)) ([5da583a](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/5da583a43782a3619ec8d77e74c0bd6bb10bbc5f))
* use config_fields tables for the system components ([#318](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/318)) ([7eeb807](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/7eeb807c81f259d46ceb063c07160346e478f509))

## [1.5.1](https://github.com/AaronLionsheep/ShellyNGMQTT/compare/v1.5.0...v1.5.1) (2026-12-03)


### Miscellaneous Chores

* add device registry and family classes for Gen3/Gen4 support ([#218](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/218)) ([bb5007b](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/bb5007b6e10225b9a2f6463e895cef9a25c3b733))
* **deps:** update astral-sh/setup-uv action to v10.4.1 ([#250](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/250)) ([dcc3830](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/dcc3830bef0f7d7960050d6d351dd69067f485e1))
* **deps:** update dependency habluetooth to v7.2.2 ([#215](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/215)) ([24fa947](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/24fa9470632fa87aceea016249eb8e92c660d18e))
* **device:** verify Shelly BLU Button1 ([#262](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/262)) ([c6d2fda](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/c6d2fda0be8be7effecd511f8364cb6ea2ea639b))
* **device:** verify Shelly BLU Distance ([#260](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/260)) ([29221b2](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/29221b268ccea3ebdefb4217d439b9bba6f67319))
* **device:** verify Shelly BLU Door/Window ([#264](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/264)) ([0991e8d](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/0991e8df04caf84796cda32f3bfa8ec956188b87))
* **device:** verify Shelly Plus WallDimmer ([#258](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/258)) ([967fbe5](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/967fbe5dfc81922577eb1aa3b1881797c9d100be))
* group BLU and BLU ZB model classes into family files ([#266](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/266)) ([21ce2ae](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/21ce2ae3b4cc4a77e4b76feaeac42d4453b52412))
* include refactors in the changelog ([#267](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/267)) ([a242e35](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/a242e352e3ea95c2c79cb245610f72eb894c0a68))
* split devices into mqtt and blu packages ([#268](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/268)) ([9045ce8](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/9045ce87454e8b88d6ed45a788b5ec5ae97b2a70))


### Docs

* give each Shelly product its own device type ([#255](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/255)) ([b08c06f](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/b08c06f11cf0021a061a820594c12dc535dc25bc))

## [1.5.0](https://github.com/AaronLionsheep/ShellyNGMQTT/compare/v1.4.3...v1.5.0) (2026-11-30)


### Features

* **device:** add Shelly BLU Button Tough 1 ZB ([#144](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/144)) ([a002b16](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/a002b16ea85d3110ae78c0f3339cc9c63b2c8e43))
* **device:** add Shelly BLU Door/Window ZB ([#145](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/145)) ([f09150c](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/f09150cb3ad8b3283cfeae1f70681d6bc3685f6f))
* **device:** add Shelly BLU H&T Display ZB ([#146](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/146)) ([bfe8f95](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/bfe8f95c89a14aae76cac675dcc9dbd3a2144c0c))
* **device:** add Shelly BLU H&T ZB ([#147](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/147)) ([4ff28c2](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/4ff28c2ea0bcc6c6d5fe88b094a0c4d7e229445a))
* **device:** add Shelly BLU Motion ZB ([#148](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/148)) ([cbb64f8](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/cbb64f8dbd7f67bae5295093a18cfd93748b9bbe))
* **device:** add Shelly BLU RC Button 4 ZB ([#149](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/149)) ([759fd89](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/759fd890d591180e63dc8024f7738a09ecbdcbd2))
* **device:** add Shelly BLU Remote Control ZB ([#150](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/150)) ([6863ff5](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/6863ff5034f85569b236f421bdce6b2f790c0f5a))
* **device:** add Shelly BLU Wall Switch 4 ([#169](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/169)) ([47f69d3](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/47f69d3cb0df2a9cd230bc7e9f918b8138d356f9))
* **device:** add Shelly BLU Wall Switch 4 ZB ([#151](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/151)) ([0ec85ea](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/0ec85eaf0c8115453fb77e31725cba2f0f9adadd))
* **device:** add Shelly Plus 0-10V Dimmer ([#206](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/206)) ([166689a](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/166689a744db99228910935684258a29f0777eef))
* **device:** add Shelly Plus PM Mini ([#61](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/61)) ([4d32c70](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/4d32c703a1e4f283800d2b6af291e9381fe4d3f9))
* **device:** add Shelly Pro 3 ([#205](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/205)) ([94dce70](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/94dce70ed497344faf0213ba9a51a1cb8ed45dad))
* **device:** add Shelly Pro Dimmer 0/1-10V PM ([#209](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/209)) ([65aed1c](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/65aed1c6b752598e75451201db6fc17adad5d2ba))
* **device:** add Shelly Pro Dimmer 1 PM ([#207](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/207)) ([4941d30](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/4941d30645136680f53f8f8da4f7f4caac1e8c8e))
* **device:** add Shelly Pro Dimmer 2 PM ([#208](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/208)) ([2c0b322](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/2c0b322de9875441000dd8c142cf396929d9841d))
* **device:** add Shelly Pro Dual Cover PM ([#210](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/210)) ([a695dff](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/a695dff5775f44099f31da1225688e4fb0209a10))
* flag unverified devices and automate verification reports ([#152](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/152)) ([722f422](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/722f4222c60b96e688281d2710374094e36adbca))


### Bug Fixes

* apply Supports props to every model on start ([#195](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/195)) ([59885a8](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/59885a8470f524df37aa531ed5bd33b6879f636f))
* hide cover profile for Shelly Pro 2 ([#174](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/174)) ([235c514](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/235c5142ce05331c6e2bd4fb4f567b5a8ed9b32a))
* include model verification warning in device dialog height ([#176](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/176)) ([0e39c59](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/0e39c59f70c4517db7e61f1dac39579509a494d5))
* log readable RPC errors with the device name ([#171](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/171)) ([849b104](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/849b1047265bfb78cfb721683d6897e9a95fd14f))
* make verification firmware optional and stop prefilling the model dropdown ([#170](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/170)) ([808abdd](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/808abdd3a197210c983ef9d66e379c4cbf82e8dd))


### Miscellaneous Chores

* Add gh to development environment ([#179](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/179)) ([b421546](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/b421546d523e85e09c31d8247d55cb1c94076d2e))
* combine test coverage and report diff coverage on PRs ([#197](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/197)) ([e4e07db](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/e4e07db01505899e8a52011dfd00897315c4f3e1))
* **deps:** refresh pip-compile outputs ([#200](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/200)) ([000ea34](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/000ea3482cbfd7728e08d1a3912dfc08ff5cc532))
* **deps:** refresh pip-compile outputs ([#202](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/202)) ([2c86e72](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/2c86e727737e28bc96100a3c5fb227b917c2d427))
* **deps:** update dependency habluetooth to v7.2.1 ([#201](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/201)) ([eda3047](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/eda3047a50b49ef654d1d7517f73366984d51d95))
* **deps:** update dependency python to 3.15 ([#198](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/198)) ([9c0c3f3](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/9c0c3f33b629cbfd07da68929ff44bad7f6f726f))
* **device:** Update device list ([#172](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/172)) ([32bfc11](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/32bfc111bd544ca2a5b32614eade91d72b53bfef))
* **device:** verify Shelly BLU H&T ([#163](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/163)) ([45e15fe](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/45e15fe7e057cf1cc12f51c1c5cdf9eea2db3576))
* **device:** verify Shelly BLU Motion ([#167](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/167)) ([264dbae](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/264dbae5b8d66160c73a85326fab93680ba82168))
* **device:** verify Shelly BLU Motion ZB ([#165](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/165)) ([bca9620](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/bca9620491b7fea8767629ebc0c24a8dfc37ae9e))
* **device:** verify Shelly BLU Remote Control ZB ([#204](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/204)) ([e3add7d](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/e3add7de41b2c16bf7c8715907f7f3c860f2c55a))
* **ui:** style device profile like other config fields ([#178](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/178)) ([ef8d87d](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/ef8d87d0c89bf4f6d9496703b20dc6fc2f174367))


### Docs

* link the Shelly Plus 1 PM Mini in supported devices ([#194](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/194)) ([2e1ee75](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/2e1ee751ab11cf65cac2854245b44cc9dec5ffed))
* Update Shelly Pro 3 link in supported-devices.md ([#212](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/212)) ([012825e](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/012825ec89203a9319f9bc61e727d39fd1ccdb05))

## [1.4.3](https://github.com/AaronLionsheep/ShellyNGMQTT/compare/v1.4.2...v1.4.3) (2026-11-24)


### Bug Fixes

* **component/light:** Support BrightenBy and DimBy actions ([#134](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/134)) ([830be83](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/830be830a3b809966304a2f61422935a4aa5741a))
* **device:** Update Shelly Pro 2 PM to support the cover profile ([#135](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/135)) ([9da33f5](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/9da33f571b3b925a7e5adb23eb3fb13994ebcd46))
* remove plugin folder path log on startup ([#157](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/157)) ([ef185f4](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/ef185f4b468baeaf2c8c25516a601baa2626aa7d))


### Miscellaneous Chores

* **deps:** update amannn/action-semantic-pull-request action to v6.1.4 ([#158](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/158)) ([4593901](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/4593901f4e1f06a437373e15d46d0c5b2f30ed76))
* run unit tests on Linux and macOS dependency checks only when dependencies change ([#160](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/160)) ([c04a015](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/c04a01531753efa41d8c3d42dd3f8fae9a96159b))

## [1.4.2](https://github.com/AaronLionsheep/ShellyNGMQTT/compare/v1.4.1...v1.4.2) (2026-11-24)


### Miscellaneous Chores

* **release:** Checkout code to bundle release artifact ([#154](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/154)) ([408f60d](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/408f60da3332dbad0aa501c3aa21f0c2784b158c))

## [1.4.1](https://github.com/AaronLionsheep/ShellyNGMQTT/compare/1.4.0...v1.4.1) (2026-11-22)


### Miscellaneous Chores

* Automated releases with release-please ([#127](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/127)) ([abfc39a](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/abfc39a696b77b7fb2d96eed3a73955addd004ff))
* lock requirements with a universal uv lockfile ([#131](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/131)) ([4a28439](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/4a284397c8a0c2d73e29f237d86afbc2ba849bd2))
* **release:** Show ci entries in the changelog ([#133](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/133)) ([feffe3e](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/feffe3e599cbf2e99a4112e19163c6fa7ac8faca))
* use '=' option syntax in lockfile header for Renovate ([#132](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/132)) ([f8d8bbf](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/f8d8bbf2a807b22474fa7ed3da3ed65a5dcb7c31))


### Docs

* add AGENTS.md and document release process ([#128](https://github.com/AaronLionsheep/ShellyNGMQTT/issues/128)) ([9fc7464](https://github.com/AaronLionsheep/ShellyNGMQTT/commit/9fc74648f616c7c559febb22b6821c652ca201fe))
