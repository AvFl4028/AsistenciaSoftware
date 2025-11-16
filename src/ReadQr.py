import cv2

cap = cv2.VideoCapture(0)
detector = cv2.QRCodeDetector()

while True:
    ret, frame = cap.read()
    if not ret:
        break

    data, bbox, _ = detector.detectAndDecode(frame)

    if bbox is not None:
        # Convierte las coordenadas a enteros
        bbox = bbox.astype(int)

        # Dibuja el contorno
        for i in range(len(bbox[0])):
            pt1 = tuple(bbox[0][i])
            pt2 = tuple(bbox[0][(i + 1) % len(bbox[0])])
            cv2.line(frame, pt1, pt2, color=(0, 255, 0), thickness=2)

        # Si hay datos, mostrar
        if data:
            print(f"✅ QR detectado: {data}")
            x, y = bbox[0][0]
            cv2.putText(
                frame, data, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2
            )

    cv2.imshow("Lector QR", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
