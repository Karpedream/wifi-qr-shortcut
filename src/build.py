#!/usr/bin/env python3
"""Generate the unsigned Wi-Fi QR shortcuts (property lists), one per language."""
import plistlib
import sys
import uuid
from pathlib import Path

NAMESPACE = uuid.UUID("6f1c1b0e-8a55-4b0e-9d5e-3f0f6a1f7c11")
PLACEHOLDER = "\ufffc"

# One pass, so backslashes added by the escaping are never escaped again.
ESCAPE_FIND = r'([\\;,:"])'
ESCAPE_REPLACE = r"\\$1"

# Blue background and QR symbol, from Apple's built-in Shortcuts icons.
ICON_BLUE, QR_CODE_GLYPH = 463140863, 59819

# Saved codes stay on the device: neither location is part of iCloud Drive.
# Every language uses the same subfolder, so they share the codes.
CODES_FOLDER = "WiFi-QR Codes"
MAC_FOLDER = {
    "fileLocation": {"WFFileLocationType": "Home", "relativeSubpath": "Pictures"},
    "filename": "Pictures",
    "displayName": "Pictures",
}
IOS_FOLDER = {
    "fileLocation": {"WFFileLocationType": "LocalStorage", "relativeSubpath": "",
                     "fileProviderDomainID": "com.apple.FileProvider.LocalStorage"},
    "filename": "File Provider Storage",
    "displayName": "On My iPhone",
}

# {network} becomes the network name. Spanish covers Latin America and Spain,
# where Apple names some buttons and apps differently.
MESSAGES = {
    "en": {
        "no_wifi_title": "No Wi-Fi network found",
        "no_wifi": "Connect to Wi-Fi first. On a Mac, also check that Shortcuts "
                   "can use Location Services.",
        "copy_title": "Copy the Wi-Fi password",
        "copy": "In Settings, tap the info button next to {network}, tap "
                "Password, then Copy. Then come back to Shortcuts.",
        "paste": "Paste the password for {network}. On a Mac, copy it from "
                 "Passwords, under Wi-Fi. Leave empty for an open network.",
        "regenerate_title": "Regenerate the QR code?",
        "regenerate": "If the Wi-Fi password has changed, click OK. If you're "
                      "done, click Cancel.",
        "changed": "Has the Wi-Fi password changed?",
        "done_button": "I'm done",
        "regenerate_button": "Regenerate",
    },
    "es": {
        "no_wifi_title": "No se encontró una red Wi-Fi",
        "no_wifi": "Primero conéctate a una red Wi-Fi. En una Mac, revisa también "
                   "que Atajos pueda usar la localización.",
        "copy_title": "Copia la contraseña del Wi-Fi",
        "copy": "En Configuración o Ajustes, toca el botón de información junto a "
                "{network}, toca Contraseña y luego Copiar. Después, vuelve a Atajos.",
        "paste": "Pega la contraseña de {network}. En una Mac, cópiala de la app "
                 "Contraseñas, en Wi-Fi. Déjala vacía si la red es abierta.",
        "regenerate_title": "¿Regenerar el código QR?",
        "regenerate": "Si la contraseña del Wi-Fi cambió, haz clic en OK o "
                      "Aceptar. Si ya terminaste, haz clic en Cancelar.",
        "changed": "¿Cambió la contraseña del Wi-Fi?",
        "done_button": "Ya terminé",
        "regenerate_button": "Regenerar",
    },
}

IS_GREATER_THAN, CONTAINS, HAS_ANY_VALUE, HAS_NO_VALUE = 2, 99, 100, 101


def uid(name):
    """Stable identifiers keep rebuilds identical."""
    return str(uuid.uuid5(NAMESPACE, name)).upper()


def output(name):
    return {"Type": "ActionOutput", "OutputUUID": uid(name), "OutputName": name}


def variable(name):
    return {"Type": "Variable", "VariableName": name}


def attach(ref):
    return {"Value": ref, "WFSerializationType": "WFTextTokenAttachment"}


def text(*parts):
    """Join plain strings and variable references into one text field."""
    string, attachments = "", {}
    for part in parts:
        if isinstance(part, str):
            string += part
        else:
            position = len(string.encode("utf-16-le")) // 2
            attachments[f"{{{position}, 1}}"] = part
            string += PLACEHOLDER
    return {
        "Value": {"string": string, "attachmentsByRange": attachments},
        "WFSerializationType": "WFTextTokenString",
    }


def action(identifier, name=None, **params):
    if name:
        params["UUID"] = uid(name)
    return {
        "WFWorkflowActionIdentifier": "is.workflow.actions." + identifier,
        "WFWorkflowActionParameters": params,
    }


def if_else(name, ref, condition, then, otherwise=(), **params):
    def step(mode, **extra):
        return action("conditional", GroupingIdentifier=uid(name),
                      WFControlFlowMode=mode, **extra)

    start = step(0, WFCondition=condition,
                 WFInput={"Type": "Variable", "Variable": attach(ref)}, **params)
    middle = [step(1), *otherwise] if otherwise else []
    return [start, *then, *middle, step(2)]


def escape(name, ref):
    return action("text.replace", name, WFInput=text(ref),
                  WFReplaceTextFind=ESCAPE_FIND,
                  WFReplaceTextReplace=ESCAPE_REPLACE,
                  WFReplaceTextRegularExpression=True)


def menu(name, prompt, choices):
    """choices maps each title to the actions it runs."""
    def step(mode, **extra):
        return action("choosefrommenu", GroupingIdentifier=uid(name),
                      WFControlFlowMode=mode, **extra)

    steps = [step(0, WFMenuPrompt=prompt, WFMenuItems=list(choices))]
    for title, actions in choices.items():
        steps += [step(1, WFMenuItemTitle=title), *actions]
    return [*steps, step(2)]


def make_qr(name, *payload):
    return [
        action("generatebarcode", name, WFText=text(*payload),
               WFQRErrorCorrectionLevel="Medium"),
        action("setvariable", WFVariableName="New Code",
               WFInput=attach(output(name))),
    ]


def show(ref):
    return action("previewdocument", WFInput=attach(ref))


def find_code(name, folder, path):
    return [
        action("documentpicker.open", name, WFFile=folder, WFGetFilePath=path,
               WFShowFilePicker=False, WFFileErrorIfNotFound=False),
        action("setvariable", WFVariableName="Saved Code",
               WFInput=attach(output(name))),
    ]


def save_code(folder, path):
    return [action("documentpicker.save", WFInput=attach(variable("New Code")),
                   WFFolder=folder, WFFileDestinationPath=path,
                   WFAskWhereToSave=False, WFSaveFileOverwrite=True)]


def build_actions(language="en"):
    ssid = output("Network Name")
    messages = MESSAGES[language]

    def with_network(key):
        before, after = messages[key].split("{network}")
        return text(before, ssid, after)

    password = output("Confirmed Password")
    path = text(CODES_FOLDER + "/WiFi-QR ", output("File Name"), ".png")

    def by_device(name, mac, ios):
        return if_else(name, output("Device Model"), CONTAINS, mac, ios,
                       WFConditionalActionString="Mac")

    # Passwords unlocks with Touch ID, or the Mac password when there is none.
    mac = [
        action("openapp", WFAppIdentifier="com.apple.Passwords",
               WFSelectedApp={"BundleIdentifier": "com.apple.Passwords",
                              "Name": "Passwords",
                              "TeamIdentifier": "0000000000"}),
    ]
    ios = [
        action("alert", WFAlertActionTitle=messages["copy_title"],
               WFAlertActionMessage=with_network("copy"),
               WFAlertActionCancelButtonShown=True),
        action("url", "Settings Link", WFURLActionURL="prefs:root=WIFI"),
        action("openurl", WFInput=attach(output("Settings Link"))),
        action("waittoreturn"),
    ]

    return [
        action("getwifi", "Network Name", WFNetworkDetailsNetwork="Wi-Fi",
               WFWiFiDetail="Network Name"),
        *if_else("No Wi-Fi", ssid, HAS_NO_VALUE, [
            action("alert", WFAlertActionTitle=messages["no_wifi_title"],
                   WFAlertActionMessage=messages["no_wifi"],
                   WFAlertActionCancelButtonShown=False),
            action("exit"),
        ]),
        action("getdevicedetails", "Device Model", WFDeviceDetail="Device Model"),
        # Slashes and colons are not safe in file names.
        action("text.replace", "File Name", WFInput=text(ssid),
               WFReplaceTextFind="[/:]", WFReplaceTextReplace="-",
               WFReplaceTextRegularExpression=True),
        *by_device("Find Code", find_code("Mac Code", MAC_FOLDER, path),
                   find_code("iOS Code", IOS_FOLDER, path)),
        *if_else("Has Saved Code", variable("Saved Code"), HAS_ANY_VALUE, [
            show(variable("Saved Code")),
            # A Mac menu needs two clicks, but an alert needs one. Cancel ends
            # the shortcut. Alerts can't rename their OK and Cancel buttons.
            *by_device("Next Step", [
                action("alert", WFAlertActionTitle=messages["regenerate_title"],
                       WFAlertActionMessage=messages["regenerate"],
                       WFAlertActionCancelButtonShown=True),
            ], menu("Next Step Menu", messages["changed"], {
                messages["done_button"]: [action("exit")],
                messages["regenerate_button"]: [],
            })),
        ]),
        *by_device("Get Password", mac, ios),
        # People paste the password themselves, so no clipboard access is needed.
        action("ask", "Confirmed Password", WFInputType="Text",
               WFAskActionPrompt=with_network("paste"),
               WFAllowsMultilineText=False),
        escape("Escaped Name", ssid),
        action("count", "Password Length", WFCountType="Characters",
               Input=attach(password)),
        *if_else("Has Password", output("Password Length"), IS_GREATER_THAN, [
            escape("Escaped Password", password),
            *make_qr("Secured QR Code", "WIFI:T:WPA;S:", output("Escaped Name"),
                     ";P:", output("Escaped Password"), ";;"),
        ], make_qr("Open QR Code", "WIFI:T:nopass;S:", output("Escaped Name"),
                   ";;"), WFNumberValue="0"),
        *by_device("Save Code", save_code(MAC_FOLDER, path),
                   save_code(IOS_FOLDER, path)),
        show(variable("New Code")),
    ]


def build_workflow(language="en"):
    return {
        "WFWorkflowMinimumClientVersion": 900,
        "WFWorkflowMinimumClientVersionString": "900",
        "WFWorkflowClientVersion": "2607.0.2",
        "WFWorkflowIcon": {"WFWorkflowIconStartColor": ICON_BLUE,
                           "WFWorkflowIconGlyphNumber": QR_CODE_GLYPH},
        "WFWorkflowImportQuestions": [],
        "WFWorkflowInputContentItemClasses": [],
        "WFWorkflowOutputContentItemClasses": [],
        "WFWorkflowTypes": [],
        "WFWorkflowHasShortcutInputVariables": False,
        "WFWorkflowActions": build_actions(language),
    }


if __name__ == "__main__":
    language, destination = sys.argv[1], Path(sys.argv[2])
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(
        plistlib.dumps(build_workflow(language), fmt=plistlib.FMT_BINARY))
