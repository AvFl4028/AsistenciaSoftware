# gui.py
import flet as ft
import camera as camera_module
import threading
import time
import base64
import cv2


def main(page: ft.Page):
    # --- Configuración de la ventana ---
    page.title = "Aplicación de Asistencia"
    page.window_width = 700
    page.window_height = 600
    page.theme_mode = ft.ThemeMode.DARK  # modo oscuro por defecto
    page.scroll = "auto"  # habilitar scroll vertical
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.vertical_alignment = ft.MainAxisAlignment.CENTER

    # --- Variables UI ---
    selected_file = ft.Text(
        "Ningún archivo seleccionado aún",
        size=14,
        color="grey",
        text_align=ft.TextAlign.CENTER,
    )
    qr_data = ft.Text(
        "Datos del QR aparecerán aquí",
        size=16,
        color="cyan",
        weight=ft.FontWeight.BOLD,
        text_align=ft.TextAlign.CENTER,
    )
    excel_file_path: str = ""

    def load_image_base64(path):
        with open(path, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")

    camera_closed_img = load_image_base64("img/camera.jpg")

    # --- Crear image_view con placeholder ---
    image_view = ft.Image(
        src_base64=camera_closed_img,  # <-- ruta a tu imagen
        width=560,
        height=360,
        fit=ft.ImageFit.CONTAIN,
        border_radius=8,
    )

    # --- Lógica del file picker ---
    def on_file_picked(e: ft.FilePickerResultEvent):
        nonlocal excel_file_path
        if e.files:
            path = e.files[0].path
            excel_file_path = path
            selected_file.value = f"📂 Archivo seleccionado:\n{path}"
            selected_file.color = "green"
        else:
            selected_file.value = "❌ No se seleccionó ningún archivo"
            selected_file.color = "red"
        selected_file.update()

    file_picker = ft.FilePicker(on_result=on_file_picked)
    page.overlay.append(file_picker)

    open_button = ft.ElevatedButton(
        text="📁 Seleccionar archivo",
        icon=ft.Icons.FOLDER_OPEN,
        style=ft.ButtonStyle(
            padding=18,
            shape=ft.RoundedRectangleBorder(radius=12),
            bgcolor="bluegrey700",
        ),
        on_click=lambda _: file_picker.pick_files(allow_multiple=False),
    )

    # --- Cámara ---
    camera = camera_module.Camera(page)

    # Hebra que actualiza imagen y QR mientras la cámara esté corriendo
    def camera_update_loop():
        try:
            while camera.running:
                frame_b64 = None
                # Intentar obtener base64 directamente (si la clase lo implementa)
                try:
                    if hasattr(camera.camera, "get_frame_base64"):
                        frame_b64 = camera.camera.get_frame_base64()
                    else:
                        # Si no hay método, obtener frame (numpy) y codificar
                        if hasattr(camera.camera, "get_frame"):
                            frame = camera.camera.get_frame()
                            if frame is not None:
                                _, buffer = cv2.imencode(".jpg", frame)
                                frame_b64 = base64.b64encode(buffer).decode("utf-8")
                except Exception:
                    # no hagas que la hebra muera por un fallo puntual
                    frame_b64 = None

                if frame_b64:
                    image_view.src_base64 = frame_b64
                    try:
                        image_view.update()
                    except Exception:
                        pass

                # Obtener dato de QR y actualizar si hay
                try:
                    if hasattr(camera.camera, "get_qrData"):
                        data = camera.camera.get_qrData()
                        if data:
                            qr_data.value = f"🔍 QR detectado:\n{data}"
                            qr_data.color = "green"
                            qr_data.update()
                except Exception:
                    pass

                time.sleep(0.03)  # ~30 FPS de actualización (ajustable)
        except Exception as e:
            print("Error en camera_update_loop:", e)

    # Abrir cámara y lanzar hebra
    def openCamera(e):
        if not camera.running:
            camera.start(excel_file_path)
            threading.Thread(target=camera_update_loop, daemon=True).start()

    # Cerrar cámara y limpiar preview
    def closeCamera(e):
        if camera.running:
            camera.close()
            # limpiar preview y mostrar mensaje
            image_view.src_base64 = camera_closed_img
            image_view.update()
            qr_data.value = "📷 Cámara cerrada"
            qr_data.color = "red"
            qr_data.update()

    # --- Botones cámara ---
    open_camera_btn = ft.ElevatedButton(
        text="▶ Abrir Cámara",
        icon=ft.Icons.VIDEO_CAMERA_FRONT,
        style=ft.ButtonStyle(
            color="white",
            bgcolor="blue",
            padding=18,
            shape=ft.RoundedRectangleBorder(radius=12),
        ),
        on_click=openCamera,
    )

    close_camera_btn = ft.ElevatedButton(
        text="⏹ Cerrar Cámara",
        icon=ft.Icons.VIDEO_CAMERA_BACK,
        style=ft.ButtonStyle(
            color="white",
            bgcolor="red",
            padding=18,
            shape=ft.RoundedRectangleBorder(radius=12),
        ),
        on_click=closeCamera,
    )

    # --- Layout principal (cámara aparece antes de datos del QR) ---
    page.add(
        ft.Container(
            
            content=ft.Column(
                [
                    ft.Text(
                        "📸 Aplicación de Cámara y Lectura de QR",
                        size=22,
                        weight=ft.FontWeight.BOLD,
                        text_align=ft.TextAlign.CENTER,
                        color="cyan",
                        
                    ),
                    ft.Text(
                        "Selecciona un archivo de Excel y abre la cámara para registrar asistencia escaneando códigos QR.",
                        size=14,
                        color="grey",
                        text_align=ft.TextAlign.CENTER,
                    ),
                    ft.Divider(height=18, thickness=1, color="grey"),
                    selected_file,
                    ft.Row(
                        [open_button, open_camera_btn, close_camera_btn],
                        alignment=ft.MainAxisAlignment.CENTER,
                        spacing=12,
                    ),
                    ft.Divider(height=18, thickness=1, color="grey"),
                    # --- PREVIEW DE LA CÁMARA ---
                    ft.Container(
                        content=image_view,
                        padding=10,
                        border_radius=8,
                        bgcolor="black",
                        width=560,
                    ),
                    ft.Divider(height=12, thickness=1, color="grey"),
                    # --- DATOS DEL QR ---
                    qr_data,
                    ft.Text(
                        "📋 Asegúrate de seleccionar el archivo antes de iniciar la cámara.",
                        size=12,
                        color="grey",
                        italic=True,
                        text_align=ft.TextAlign.CENTER,
                    ),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=12,
            ),
            margin=20,
            border_radius=12,
            bgcolor="#101010",
            shadow=ft.BoxShadow(spread_radius=1, blur_radius=12, color="grey"),
            width=600,
        )
    )


ft.app(target=main)
