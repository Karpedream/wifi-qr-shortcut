<div align="center">

**English** · [Español](README.es.md)

<img src="docs/images/hero.png" alt="Wi-Fi QR: share your Wi-Fi with a quick scan, on iPhone or Android" width="800">

<br><br>

<a href="../../raw/main/dist/WiFi-QR.shortcut"><img src="https://img.shields.io/badge/Download_in_English-0B4FB3?style=for-the-badge&logo=apple&logoColor=white" alt="Download the shortcut in English" height="44"></a>
&nbsp;
<a href="../../raw/main/dist/WiFi-QR-ES.shortcut"><img src="https://img.shields.io/badge/Descargar_en_espa%C3%B1ol-159FD6?style=for-the-badge&logo=apple&logoColor=white" alt="Descargar el atajo en español" height="44"></a>

iPhone, iPad and Mac · Free and open source

</div>

## Features

- **Works for every guest:** iPhone and Android cameras can both scan the code to join.
- **No password typing:** copy it with Face ID or Touch ID, then paste it.
- **Ready next time:** your QR code is saved on your device, so you only paste the password once per network.
- **Private by design:** it makes no network requests and never reads your clipboard.

## Install

1. On your iPhone, iPad or Mac, download the version you want:
   - **English (default):** [WiFi-QR.shortcut](../../raw/main/dist/WiFi-QR.shortcut)
   - **Spanish:** [WiFi-QR-ES.shortcut](../../raw/main/dist/WiFi-QR-ES.shortcut)
2. Open the downloaded file. On iPhone and iPad, it's in the **Files** app under **Downloads**.
3. Tap or click **Add Shortcut**.

Both versions work the same way and share the same saved codes.

The Mac version needs macOS 15 or later.

## Use

### iPhone and iPad

1. Run **WiFi-QR**. It opens Wi-Fi settings.
2. Tap the info button next to your network, tap **Password**, then **Copy**.
3. Go back to Shortcuts and paste the password. Your QR code appears.

### Mac

1. Run **WiFi-QR**. It opens the Passwords app.
2. Unlock it with Touch ID, or your Mac password if Touch ID isn't available.
3. Under **Wi-Fi**, choose your network and copy the password.
4. Paste it into the shortcut's window and click **Done**. Your QR code appears.

For an open network, leave the password empty.

### Share again

Run **WiFi-QR** on the same network and your saved code appears right away. If the Wi-Fi password has
changed, close the code and choose **Regenerate** on iPhone and iPad, or **OK** on a Mac. The new code replaces the old one.
Otherwise, choose **I'm done** or **Cancel**.

Codes are saved as `WiFi-QR <network>.png` in a folder called **WiFi-QR Codes**. On iPhone and iPad, it's in
**Files > On My iPhone** (or **On My iPad**). On a Mac, it's in **Pictures**.
To remove one, delete that file.

## Troubleshooting

- **No Wi-Fi network found on a Mac:** allow Shortcuts in **System Settings > Privacy & Security > Location Services**.
- **Can't see the shortcut's window on a Mac:** move or minimize the Passwords window.
- **Not supported:** WEP, hidden and enterprise networks.

Apple's Passwords app can also show a code: choose **Wi-Fi**, your network, then **Show Network QR Code**.

## Build from source

You need a Mac signed in to iCloud, and Python 3. You don't need Xcode.

```sh
./build.sh
```

This tests, builds and signs the shortcut in both languages. Signing sends it to Apple, without any of your Wi-Fi details.
To redraw the images, run `swift scripts/generate-images.swift` (needs Apple's Command Line Tools).

## Privacy and license

The shortcut never touches your clipboard, so the password you copied stays there until you copy something else.
The shortcut doesn't save your password as text, but the saved QR code contains it. Anyone who can open, scan or
photograph the code can join your network. Codes aren't saved to iCloud Drive, though device backups may include them.

Released under the [MIT License](LICENSE). Not affiliated with or endorsed by Apple.
