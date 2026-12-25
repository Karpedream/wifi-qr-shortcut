<div align="center">

[English](README.md) · **Español**

<img src="docs/images/hero.es.png" alt="Wi-Fi QR: comparte tu Wi-Fi con un escaneo, en iPhone o Android" width="800">

<br><br>

<a href="../../raw/main/dist/WiFi-QR-ES.shortcut"><img src="https://img.shields.io/badge/Descargar_en_espa%C3%B1ol-159FD6?style=for-the-badge&logo=apple&logoColor=white" alt="Descargar el atajo en español" height="44"></a>
&nbsp;
<a href="../../raw/main/dist/WiFi-QR.shortcut"><img src="https://img.shields.io/badge/Download_in_English-0B4FB3?style=for-the-badge&logo=apple&logoColor=white" alt="Download the shortcut in English" height="44"></a>

iPhone, iPad y Mac · Gratis y de código abierto

</div>

## Características

- **Funciona para todos tus invitados:** las cámaras de iPhone y Android pueden escanear el código para conectarse.
- **Sin escribir la contraseña:** cópiala con Face ID o Touch ID y luego pégala.
- **Listo para la próxima vez:** tu código QR se guarda en tu dispositivo, así que solo pegas la contraseña una vez por red.
- **Privado por diseño:** no se conecta a internet y nunca lee tu portapapeles.

## Instalar

1. En tu iPhone, iPad o Mac, descarga la versión que quieras:
   - **Español:** [WiFi-QR-ES.shortcut](../../raw/main/dist/WiFi-QR-ES.shortcut)
   - **Inglés (predeterminada):** [WiFi-QR.shortcut](../../raw/main/dist/WiFi-QR.shortcut)
2. Abre el archivo descargado. En iPhone y iPad, está en la app **Archivos**, en **Descargas**.
3. Elige **Agregar atajo** (**Añadir atajo** en España).

En Mac necesitas macOS 15 o posterior.

Las dos versiones funcionan igual y comparten los códigos guardados.

## Usar

### iPhone y iPad

1. Ejecuta **WiFi-QR-ES**. Se abre la configuración de Wi-Fi.
2. Toca el botón de información junto a tu red, toca **Contraseña** y luego **Copiar**.
3. Vuelve a Atajos y pega la contraseña. Aparece tu código QR.

### Mac

1. Ejecuta **WiFi-QR-ES**. Se abre la app Contraseñas.
2. Desbloquéala con Touch ID, o con la contraseña de tu Mac si no tienes Touch ID.
3. En **Wi-Fi**, elige tu red y copia la contraseña.
4. Pégala en la ventana del atajo y confirma. Aparece tu código QR.

Si la red es abierta, deja la contraseña vacía.

### Compartir de nuevo

Ejecuta **WiFi-QR-ES** en la misma red y tu código guardado aparece de inmediato. Si la contraseña del Wi-Fi cambió,
cierra el código y elige **Regenerar** en iPhone y iPad, u **OK** (**Aceptar** en España) en Mac. El código nuevo reemplaza al anterior.
Si no cambió, elige **Ya terminé** o **Cancelar**.

Los códigos se guardan como `WiFi-QR <red>.png` en una carpeta llamada **WiFi-QR Codes**. En iPhone y iPad, está en
**Archivos > En mi iPhone** (o **En mi iPad**). En Mac, está en **Imágenes**.
Para eliminar uno, borra ese archivo.

## Solución de problemas

- **No se encontró una red Wi-Fi en una Mac:** permite que Atajos use la localización en **Configuración del Sistema**
  (**Ajustes del Sistema** en España) **> Privacidad y seguridad**.
- **No ves la ventana del atajo en una Mac:** mueve o minimiza la ventana de Contraseñas.
- **No compatible:** redes WEP, ocultas y empresariales.

La app Contraseñas de Apple también puede mostrar un código QR: elige **Wi-Fi**, luego tu red y la opción para mostrar su código QR.

## Compilar desde el código

Necesitas una Mac con sesión iniciada en iCloud y Python 3. No necesitas Xcode.

```sh
./build.sh
```

Esto prueba, compila y firma el atajo en los dos idiomas. Al firmarlo se envía a Apple, sin ningún dato de tu Wi-Fi.
Para volver a crear las imágenes, ejecuta `swift scripts/generate-images.swift` (requiere las Command Line Tools de Apple).

## Privacidad y licencia

El atajo nunca usa tu portapapeles, así que la contraseña que copiaste sigue ahí hasta que copies otra cosa.
El atajo no guarda tu contraseña como texto, pero el código QR guardado la contiene. Cualquiera que pueda abrir, escanear o
fotografiar el código puede conectarse a tu red. Los códigos no se guardan en iCloud Drive, aunque las copias de seguridad
del dispositivo pueden incluirlos.

Publicado bajo la [licencia MIT](LICENSE). Sin afiliación con Apple ni respaldo de Apple.
