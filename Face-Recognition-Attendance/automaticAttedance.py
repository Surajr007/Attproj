import tkinter as tk
from tkinter import *
import os, cv2, csv, numpy as np, pandas as pd, datetime, time

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
haarcasecade_path = os.path.join(BASE_DIR, "haarcascade_frontalface_default.xml")
trainimagelabel_path = os.path.join(BASE_DIR, "TrainingImageLabel", "Trainner.yml")
trainimage_path = os.path.join(BASE_DIR, "TrainingImage")
studentdetail_path = os.path.join(BASE_DIR, "StudentDetails", "studentdetails.csv")
attendance_path = os.path.join(BASE_DIR, "Attendance")

def subjectChoose(text_to_speech):
    def FillAttendance():
        sub = tx.get()
        if sub == "":
            text_to_speech("Please enter the subject name!!!")
            return
        try:
            recognizer = cv2.face.LBPHFaceRecognizer_create()
            recognizer.read(trainimagelabel_path)
        except:
            text_to_speech("Model not found, please train model")
            return

        facecasCade = cv2.CascadeClassifier(haarcasecade_path)
        df = pd.read_csv(studentdetail_path)
        cam = cv2.VideoCapture(0)
        col_names = ["Enrollment", "Name"]
        attendance = pd.DataFrame(columns=col_names)
        now = time.time()
        future = now + 20

        while True:
            _, im = cam.read()
            gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
            faces = facecasCade.detectMultiScale(gray, 1.2, 5)
            for (x, y, w, h) in faces:
                Id, conf = recognizer.predict(gray[y:y+h, x:x+w])
                if conf < 70:
                    aa = df.loc[df["Enrollment"] == Id]["Name"].values
                    attendance.loc[len(attendance)] = [Id, aa]
                    cv2.rectangle(im, (x, y), (x+w, y+h), (0, 260, 0), 4)
                else:
                    cv2.rectangle(im, (x, y), (x+w, y+h), (0, 25, 255), 7)
            if time.time() > future:
                break
            attendance = attendance.drop_duplicates(["Enrollment"], keep="first")
            cv2.imshow("Filling Attendance...", im)
            if cv2.waitKey(30) & 0xFF == 27:
                break

        ts = time.time()
        date = datetime.datetime.fromtimestamp(ts).strftime("%Y-%m-%d")
        timeStamp = datetime.datetime.fromtimestamp(ts).strftime("%H:%M:%S")
        Hour, Minute, Second = timeStamp.split(":")
        path = os.path.join(attendance_path, sub)
        os.makedirs(path, exist_ok=True)
        fileName = os.path.join(path, f"{sub}_{date}_{Hour}-{Minute}-{Second}.csv")
        attendance.to_csv(fileName, index=False)
        text_to_speech("Attendance Filled Successfully of " + sub)
        cam.release()
        cv2.destroyAllWindows()

    subject = Tk()
    subject.title("Subject...")
    subject.geometry("580x320")
    subject.configure(background="black")

    tk.Label(
        subject, text="Enter the Subject Name",
        bg="black", fg="green", font=("arial", 25),
    ).place(x=160, y=12)

    tk.Label(
        subject, text="Enter Subject", width=10, height=2,
        bg="black", fg="yellow", bd=5, relief=RIDGE,
        font=("times new roman", 15),
    ).place(x=50, y=100)

    global tx
    tx = tk.Entry(
        subject, width=15, bd=5, bg="black",
        fg="yellow", relief=RIDGE, font=("times", 30, "bold"),
    )
    tx.place(x=190, y=100)

    tk.Button(
        subject, text="Fill Attendance", command=FillAttendance,
        bd=7, font=("times new roman", 15),
        bg="black", fg="yellow", height=2, width=12,
        relief=RIDGE,
    ).place(x=195, y=170)

    tk.Button(
        subject, text="Check Sheets",
        command=lambda: os.startfile(os.path.join(attendance_path, tx.get())),
        bd=7, font=("times new roman", 15),
        bg="black", fg="yellow", height=2, width=10,
        relief=RIDGE,
    ).place(x=360, y=170)

    subject.mainloop()
