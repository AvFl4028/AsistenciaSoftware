import cv2
import base64
import excel as excel

class CameraControl:
    def __init__(self, camera_index=0):
        self.camera_index = camera_index
        self.cap = None
        self.is_open = False
        self.qrData = ""
        self.excel = excel.ExcelEditor("asistencia.xlsx")

    def open_camera(self):
        self.cap = cv2.VideoCapture(self.camera_index)
        if not self.cap.isOpened():
            print("❌ Error: No se pudo abrir la cámara.")
            return False
        self.is_open = True
        print("✅ Cámara abierta.")
        return True

    def close_camera(self):
        self.is_open = False
        if self.cap is not None:
            self.cap.release()
        cv2.destroyAllWindows()
        print("🔒 Cámara cerrada y recursos liberados.")

    def get_frame(self):
        if self.cap is None or not self.cap.isOpened():
            print("❌ La cámara no está abierta.")
            return None

        ret, frame = self.cap.read()

        detector = cv2.QRCodeDetector()
        if not ret:
            return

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
                self.qrData = data
                print(f"✅ QR detectado: {data}")
                # Guardar en Excel
                if self.qrData != "" and self.qrData != self.excel.actualData:
                    self.excel.pase_lista(self.qrData)

                x, y = bbox[0][0]
                cv2.putText(
                    frame, data, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2
                )
        if not ret:
            print("⚠️ Error al leer el frame.")
            return None

        return frame

    def get_qrData(self):
        return self.qrData

    def get_frame_base64(self):
        """Devuelve el frame actual codificado en base64 (formato JPEG)."""
        frame = self.get_frame()
        if frame is None:
            return None
        _, buffer = cv2.imencode(".jpg", frame)
        img_base64 = base64.b64encode(buffer).decode("utf-8")
        return img_base64


if __name__ == "__main__":
    cam = CameraControl()
    counter = 0
