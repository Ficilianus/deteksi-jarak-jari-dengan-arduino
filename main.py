import cv2
import mediapipe as mp
import math
import serial
import time

# ==============================
# KONFIGURASI BLUETOOTH
# ==============================
# Pastikan COM sesuai dengan "Outgoing" HC-05 di Device Manager
try:
    bt = serial.Serial('COM7', 9600, timeout=1)  # ganti COM7 sesuai punya kamu
    time.sleep(2)  # tunggu koneksi stabil
    print("Bluetooth connected on COM7")
except Exception as e:
    print("Gagal konek Bluetooth:", e)
    bt = None

# ==============================
# MEDIAPIPE HANDS SETUP
# ==============================
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

# Kamera index 2 (ganti kalau beda)
cap = cv2.VideoCapture(2)

# ==============================
# BATAS PENGIRIMAN DATA
# ==============================
last_send = 0  # timestamp terakhir kirim

while True:
    success, img = cap.read()
    if not success:
        continue

    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)

    if results.multi_hand_landmarks:
        for handLms in results.multi_hand_landmarks:
            h, w, _ = img.shape

            # Jempol = id 4, Telunjuk = id 8
            thumb = handLms.landmark[4]
            index = handLms.landmark[8]

            x1, y1 = int(thumb.x * w), int(thumb.y * h)
            x2, y2 = int(index.x * w), int(index.y * h)

            # Gambar titik + garis
            cv2.circle(img, (x1, y1), 10, (0, 0, 255), -1)
            cv2.circle(img, (x2, y2), 10, (0, 255, 0), -1)
            cv2.line(img, (x1, y1), (x2, y2), (255, 0, 0), 2)

            # Hitung jarak Euclidean
            distance = math.hypot(x2 - x1, y2 - y1)

            # Konversi kasar pixel -> cm (opsional)
            distance_cm = int(distance / 10)

            # Klasifikasi berdasarkan threshold
            if distance < 50:
                kategori = "1"
                status = "MENEMPEL"
                color = (0, 255, 0)
            elif distance < 200:
                kategori = "2"
                status = "DEKAT"
                color = (0, 255, 255)
            else:
                kategori = "3"
                status = "JAUH"
                color = (0, 0, 255)

            # Tampilkan info di frame
            cv2.putText(img, f"Dist: {distance_cm} cm", (50, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
            cv2.putText(img, f"Status: {status}", (50, 100),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)

            # Gambar skeleton tangan
            mp_draw.draw_landmarks(img, handLms, mp_hands.HAND_CONNECTIONS)

            # ==============================
            # KIRIM DATA KE ARDUINO (dibatasi 100ms sekali)
            # ==============================
            if bt is not None and time.time() - last_send > 0.1:
                try:
                    msg = f"{kategori}:{distance_cm}\n"
                    bt.write(msg.encode())
                    print("Kirim:", msg.strip())
                    last_send = time.time()
                except Exception as e:
                    print("BT error:", e)

    cv2.imshow("Hand Tracking", img)

    # ESC untuk keluar
    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
if bt is not None:
    bt.close()
cv2.destroyAllWindows()
