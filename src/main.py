import qrcode
import cv2
import numpy as np
import io


# Testing QR code generation and detection
def main():
    # 1. Generar el código QR y guardarlo en un buffer en memoria

    nombres = [
        "AMARO VASQUEZ ALLISSON",
        "ARRAZATE LOPEZ GUILLERMO",
        "BALDERAS ROJAS DIEGO",
        "BAUTISTA BLANCO MARIA JOSE",
        "CABRERA FUENTES ALAN OMAR",
        "CORONA REYES LUIS",
        "FLORES MELO AVIEL AXEL",
        "GARCIA GONZALEZ MAXIMO JESUS",
        "GARCIA ORDINOLA ELIZABETH",
        "GOMEZ CHAVEZ CLAUDIA GRISELL",
        "HERNANDEZ LUNA JESSICA",
        "HUERTA MONTALVO MARTHA",
        "LOPEZ MORALES MIRANDA",
        "LUNA MENDOZA CARLOS IVAN",
        "MARIN HERNANDEZ CARLOS YAEEL",
        "MONTES HERNANDEZ ISMAEL",
        "NAJERA CASANOVA EDUARDO",
        "PAZ SANCHEZ GAEL ZIZOU",
        "PLIEGO HIPOLITO SAORI",
        "RAMIREZ DOMINGUEZ ISAAC",
        "RAMIREZ PADILLA AZUL ARANZA",
        "RODRIGUEZ GARCIA ZUNDORI SOFIA",
        "RODRIGUEZ ROSETE JOHAN RAFAEL",
        "SANCHEZ CASTELLANOS NOEMI",
        "SANCHEZ MARTINEZ PAOLA BELEN",
        "TETZOYOTL MACARIO ALEX MACIEL",
        "VALLEJO RODRIGUEZ KARINA",
        "VALLEJO XICALHUA ASUCENA",
        "VELAZQUEZ SANTIAGO JUAN DANIEL",
        "VIZUETT AXEL",
    ]

    for nombre in nombres:
        qr = qrcode.make(nombre)
        qr.save(f"qrcodes/{nombre.replace(' ', '_')}.png")

    qr_data = "Aviel Axel Flores Melo"
    img_buffer = io.BytesIO()
    qrcode.make(qr_data).save(img_buffer, format="PNG")
    qrcode.make(qr_data).save("qrcode.png")

    # 2. Leer la imagen desde el buffer con OpenCV
    img_buffer.seek(0)
    # Convertir el buffer a un array de numpy
    file_bytes = np.asarray(bytearray(img_buffer.read()), dtype=np.uint8)
    # Decodificar el array de numpy en una imagen que OpenCV pueda usar
    img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)

    # 3. Detectar y decodificar el código QR
    detector = cv2.QRCodeDetector()
    data, bbox, straight_qrcode = detector.detectAndDecode(img)
    if data:
        print(f"Datos decodificados: {data}")


if __name__ == "__main__":
    main()
