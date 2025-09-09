import csv, os, cv2

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
studentdetail_path = os.path.join(BASE_DIR, "StudentDetails", "studentdetails.csv")

def TakeImage(l1, l2, haarcasecade_path, trainimage_path, message, err_screen, text_to_speech):
    if l1 == "" and l2 == "":
        text_to_speech("Please Enter the your Enrollment Number and Name.")
    elif l1 == "":
        text_to_speech("Please Enter the your Enrollment Number.")
    elif l2 == "":
        text_to_speech("Please Enter the your Name.")
    else:
        try:
            cam = cv2.VideoCapture(0)
            detector = cv2.CascadeClassifier(haarcasecade_path)
            Enrollment, Name, sampleNum = l1, l2, 0
            directory = Enrollment + "_" + Name
            path = os.path.join(trainimage_path, directory)
            os.makedirs(path, exist_ok=False)

            while True:
                ret, img = cam.read()
                gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                faces = detector.detectMultiScale(gray, 1.3, 5)
                for (x, y, w, h) in faces:
                    sampleNum += 1
                    filename = f"{Name}_{Enrollment}_{sampleNum}.jpg"
                    cv2.imwrite(os.path.join(path, filename), gray[y:y+h, x:x+w])
                    cv2.rectangle(img, (x, y), (x+w, y+h), (255, 0, 0), 2)
                    cv2.imshow("Frame", img)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break
                elif sampleNum > 50:
                    break

            cam.release()
            cv2.destroyAllWindows()

            with open(studentdetail_path, "a+", newline="") as csvFile:
                writer = csv.writer(csvFile, delimiter=",")
                writer.writerow([Enrollment, Name])

            res = "Images Saved for Enrollment : " + Enrollment + " Name : " + Name
            message.configure(text=res)
            text_to_speech(res)
        except FileExistsError:
            res = "Student Already Exists"
            message.configure(text=res)
            text_to_speech(res)
