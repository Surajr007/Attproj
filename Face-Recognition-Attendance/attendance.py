import tkinter as tk
from tkinter import *
import os
import pandas as pd
import datetime, time
import cv2
from PIL import Image, ImageTk

# project modules
import show_attendance
import takeImage
import trainImage
import automaticAttedance

# ---------- PATH FIX ----------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
haarcasecade_path = os.path.join(BASE_DIR, "haarcascade_frontalface_default.xml")
trainimagelabel_path = os.path.join(BASE_DIR, "TrainingImageLabel", "Trainner.yml")
trainimage_path = os.path.join(BASE_DIR, "TrainingImage")
studentdetail_path = os.path.join(BASE_DIR, "StudentDetails", "studentdetails.csv")
attendance_path = os.path.join(BASE_DIR, "Attendance")
UI_PATH = os.path.join(BASE_DIR, "UI_Image")

# make sure folders exist
os.makedirs(trainimage_path, exist_ok=True)
os.makedirs(os.path.dirname(studentdetail_path), exist_ok=True)
os.makedirs(attendance_path, exist_ok=True)

# ---------- WINDOW ----------
window = Tk()
window.title("BMSIT - Attendance System")
window.geometry("1280x720")
window.configure(bg="#f9f9f9")  # light background

# ---------- HEADER ----------
header = tk.Label(
    window,
    text="BMS INSTITUTE OF TECHNOLOGY & MANAGEMENT",
    bg="#A51C30",  # maroon
    fg="white",
    font=("Helvetica", 22, "bold"),
    pady=20
)
header.pack(fill="x")

# ---------- SUBTITLE ----------
subtitle = tk.Label(
    window,
    text="FACE RECOGNITION ATTENDANCE SYSTEM",
    bg="#f9f9f9",
    fg="#A51C30",
    font=("Helvetica", 18, "bold"),
    pady=15
)
subtitle.pack()

# ---------- LOAD LOGO ----------
def load_ui_image(filename, size=None):
    try:
        img = Image.open(os.path.join(UI_PATH, filename))
        if size:
            img = img.resize(size, Image.LANCZOS)
        return ImageTk.PhotoImage(img)
    except:
        return None

logo1 = load_ui_image("0001.png", (700, 100))
if logo1:
    logo_label = tk.Label(window, image=logo1, bg="#f9f9f9")
    logo_label.pack(pady=10)

# ---------- BUTTON STYLING ----------
def styled_button(master, text, command):
    btn = tk.Button(
        master,
        text=text,
        command=command,
        bg="#A51C30",
        fg="white",
        font=("Helvetica", 14, "bold"), 
        relief="flat",
        width=20,
        pady=10
    )

    def on_hover(e):
        btn["bg"] = "white"
        btn["fg"] = "#A51C30"
        btn["highlightbackground"] = "#A51C30"
        btn["highlightthickness"] = 2

    def on_leave(e):
        btn["bg"] = "#A51C30"
        btn["fg"] = "white"
        btn["highlightthickness"] = 0

    btn.bind("<Enter>", on_hover)
    btn.bind("<Leave>", on_leave)
    return btn

# ---------- REGISTER STUDENT WINDOW ----------
def TakeImageUI():
    ImageUI = Tk()
    ImageUI.title("Register Student")
    ImageUI.geometry("600x400")
    ImageUI.configure(bg="#f9f9f9")

    tk.Label(ImageUI, text="Register Student", bg="#f9f9f9", fg="#A51C30",
             font=("Helvetica", 20, "bold")).pack(pady=20)

    lbl1 = tk.Label(ImageUI, text="Enrollment No:", bg="#f9f9f9",
                    fg="black", font=("Helvetica", 14, "bold"))
    lbl1.pack()
    txt1 = tk.Entry(ImageUI, width=25, font=("Helvetica", 14))
    txt1.pack(pady=5)

    lbl2 = tk.Label(ImageUI, text="Name:", bg="#f9f9f9",
                    fg="black", font=("Helvetica", 14, "bold"))
    lbl2.pack()
    txt2 = tk.Entry(ImageUI, width=25, font=("Helvetica", 14))
    txt2.pack(pady=5)

    msg = tk.Label(ImageUI, text="", bg="#f9f9f9", fg="green",
                   font=("Helvetica", 12, "bold"))
    msg.pack(pady=10)

    def take_image():
        l1, l2 = txt1.get(), txt2.get()
        takeImage.TakeImage(
            l1, l2, haarcasecade_path, trainimage_path,
            msg, lambda: msg.config(text="⚠️ Error: Enrollment & Name required"), print
        )
        txt1.delete(0, "end")
        txt2.delete(0, "end")

    def train_image():
        trainImage.TrainImage(
            haarcasecade_path, trainimage_path,
            trainimagelabel_path, msg, print
        )

    styled_button(ImageUI, "Take Image", take_image).pack(pady=10)
    styled_button(ImageUI, "Train Image", train_image).pack(pady=10)

    ImageUI.mainloop()

# ---------- SCAN CLASSROOM ----------
def scan_classroom():
    recognizer = cv2.face.LBPHFaceRecognizer_create()
    try:
        recognizer.read(trainimagelabel_path)
    except:
        print("⚠️ Please train the model first (Train Image).")
        return

    face_cascade = cv2.CascadeClassifier(haarcasecade_path)
    df = pd.read_csv(studentdetail_path)

    cam = cv2.VideoCapture(0)
    col_names = ["Enrollment", "Name"]
    attendance = pd.DataFrame(columns=col_names)

    start_time = time.time()
    while True:
        ret, frame = cam.read()
        if not ret:
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)

        for (x, y, w, h) in faces:
            Id, conf = recognizer.predict(gray[y:y+h, x:x+w])
            if conf < 70:
                name = df.loc[df["Enrollment"] == Id]["Name"].values
                attendance.loc[len(attendance)] = [Id, name[0]]
                cv2.putText(frame, f"{Id}-{name[0]}", (x, y-10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,255,0), 2)
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 3)
            else:
                cv2.putText(frame, "Unknown", (x, y-10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,0,255), 2)
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 0, 255), 3)

        cv2.imshow("Classroom Scan - Press Q to exit", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
        if time.time() - start_time > 20:  # auto-stop after 20s
            break

    attendance = attendance.drop_duplicates(["Enrollment"], keep="first")

    ts = time.time()
    date = datetime.datetime.fromtimestamp(ts).strftime("%Y-%m-%d")
    timeStamp = datetime.datetime.fromtimestamp(ts).strftime("%H-%M-%S")
    subject = "Classroom_Scan"

    save_dir = os.path.join(attendance_path, subject)
    os.makedirs(save_dir, exist_ok=True)
    file_path = os.path.join(save_dir, f"{subject}_{date}_{timeStamp}.csv")

    attendance.to_csv(file_path, index=False)

    cam.release()
    cv2.destroyAllWindows()

    print("✅ Classroom Attendance Saved at:", file_path)

# ---------- BUTTONS ----------
btn_frame = tk.Frame(window, bg="#f9f9f9")
btn_frame.pack(pady=40)

styled_button(btn_frame, "REGISTER STUDENT", TakeImageUI).grid(row=0, column=0, padx=20, pady=10)
styled_button(btn_frame, "TAKE ATTENDANCE", lambda: automaticAttedance.subjectChoose(print)).grid(row=0, column=1, padx=20, pady=10)
styled_button(btn_frame, "VIEW ATTENDANCE", lambda: show_attendance.subjectchoose(print)).grid(row=1, column=0, padx=20, pady=10)
styled_button(btn_frame, "SCAN CLASSROOM", scan_classroom).grid(row=1, column=1, padx=20, pady=10)
styled_button(btn_frame, "EXIT", window.quit).grid(row=2, column=0, columnspan=2, pady=20)

# ---------- FOOTER ----------
footer = tk.Label(
    window,
    text="© BMS Institute of Technology & Management",
    bg="#A51C30",
    fg="white",
    font=("Helvetica", 10),
    pady=5
)
footer.pack(side="bottom", fill="x")

window.mainloop()
