# Harvest Mobile

The B1.6 presentation demo runs in Expo Go 56 on Android. It includes Home with balance privacy, demo savings and payoff buckets with optional signed APY, one-time Calendar scheduling, and two dated sample Forecast scenarios.

From the `mobile` directory on Windows, install the locked dependencies and start Metro. With the Android SDK platform tools on PATH and the emulator already running, Expo opens the preview on Android.

```powershell
npm.cmd ci
node --dns-result-order=ipv4first .\node_modules\expo\bin\cli start --go --localhost --android
```

The demo uses fixed sample balances and projections. Bucket and calendar changes last for the current session. Live data, persistence, and interest calculations belong to the future Flask, SQLite, and Python integration.

See the [B1.6 review](../docs/b1.6-forecast-review.md) for contributor attribution and emulator checks. D09 remains open.
