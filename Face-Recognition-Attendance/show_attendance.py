import pandas as pd, os, csv, tkinter as tk
from glob import glob

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
attendance_path = os.path.join(BASE_DIR, "Attendance")

def subjectchoose(text_to_speech):
    def calculate_attendance():
        Subject = tx.get()
        if Subject == "":
            text_to_speech("Please enter the subject name.")
            return
        filenames = glob(os.path.join(attendance_path, Subject, f"{Subject}*.csv"))
        if not filenames:
            text_to_speech("No attendance records found.")
            return
        df = [pd.read_csv(f) for f in filenames]
        newdf = df[0]
        for i in range(1, len(df)):
            newdf = newdf.merge(df[i], how="outer")
        newdf.fillna(0, inplace=True)
        newdf["Attendance"] = newdf.iloc[:, 2:-1].mean(axis=1).apply(lambda x: f"{int(round(x*100))}%")
        out_path = os.path.join(attendance_path, Subject, "attendance.csv")
        newdf.to_csv(out_path, index=False)

        root = tk.Tk()
        root.title("Attendance of " + Subject)
        root.configure(background="black")
        with open(out_path) as file:
            reader = csv.reader(file)
            for r, col in enumerate(reader):
                for c, row in enumerate(col):
                    label = tk.Label(
                        root, width=10, height=1, fg="yellow",
                        font=("times", 15, " bold "), bg="black",
                        text=row, relief=tk.RIDGE,
                    )
                    label.grid(row=r, column=c)
        root.mainloop()

    subject = tk.Tk()
    subject.title("Subject...")
    subject.geometry("580x320")
    subject.configure(background="black")

    tk.Label(subject, text="Which Subject of Attendance?", bg="black", fg="green", font=("arial", 25)).place(x=100, y=12)
    tk.Label(subject, text="Enter Subject", width=10, height=2, bg="black", fg="yellow", bd=5, relief=tk.RIDGE, font=("times new roman", 15)).place(x=50, y=100)

    global tx
    tx = tk.Entry(subject, width=15, bd=5, bg="black", fg="yellow", relief=tk.RIDGE, font=("times", 30, "bold"))
    tx.place(x=190, y=100)

    tk.Button(subject, text="View Attendance", command=calculate_attendance, bd=7, font=("times new roman", 15), bg="black", fg="yellow", height=2, width=12, relief=tk.RIDGE).place(x=195, y=170)
    tk.Button(subject, text="Check Sheets", command=lambda: os.startfile(os.path.join(attendance_path, tx.get())), bd=7, font=("times new roman", 15), bg="black", fg="yellow", height=2, width=10, relief=tk.RIDGE).place(x=360, y=170)

    subject.mainloop()
