import math # import math module for numeric calculations
import os # import os to handle directory paths for student data
import tkinter as tk # import tkinter and ttk widgets for desktop GUI
from collections import Counter # import counter from collections to tally grades
from dataclasses import dataclass
from tkinter import messagebox, ttk # import messagebox for data warnings and error

PINK = "#FFE6EA" # define pink theme colour pallete constants
PINK_DARK = "#F9CFD8"
BLACK = "#1A1A1A"
CHARCOAL = "#3D3D3D" # define dark charcoal and black colour for text
TEXT_COLOUR = "#1A1A1A"
ROW_EVEN = "#FFF8F6"
ROW_ODD = "#FFEAEE"
FAIL_TEXT = "#B3261E"
FONT = "Candara"
MONO_FONT = "Courier New"

COURSEWORK_MAX = 20
COURSEWORK_TOTAL = 60
EXAM_MAX = 100
TOTAL_MARKS = 160
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "studentMarks.txt")

TABLE_COLUMNS = [ # define table column headers, widhts and alignments
    ("name", "Name", 160, "w"),
    ("code", "ID", 80, "center"),
    ("coursework", "Coursework", 125, "center"),
    ("exam", "Exam", 100, "center"),
    ("percent", "Percent", 105, "center"),
    ("grade", "Grade", 85, "center"),
]

SORT_KEYS = {  # define lambda sorting keys or table columns
    "name": lambda s: s.name.lower(),
    "code": lambda s: s.code,
    "coursework": lambda s: s.courseworkTotal,
    "exam": lambda s: s.examMark,
    "percent": lambda s: s.percentage,
    "grade": lambda s: -s.percentage,
}

@dataclass # dataclass blueprint representing in individual student record
class Student:
    code: str
    name: str
    courseworkMarks: list
    examMark: int

    @property
    def courseworkTotal(self):
        return sum(self.courseworkMarks) # property method to sum coursework marks

    @property
    def totalScore(self):
        return self.courseworkTotal + self.examMark # property method to compute total combined score

    @property
    def percentage(self):
        return self.totalScore / TOTAL_MARKS * 100 # property method to calculate overall percentage score

    @property
    def grade(self):
        return next((grade for cutoff, grade in ((70, "A"), (60, "B"), (50, "C"), (40, "D")) if self.percentage >= cutoff), "F")


def loadStudents(filename):  # funbction to load and parse student records from text file
    with open(filename, "r", encoding="utf-8") as file:
        lines = [line.strip() for line in file if line.strip()]
    if not lines:
        return [], ["The file is empty."]
    students, warnings = [], []
    try:
        expectedCount = int(lines[0])
    except ValueError:
        expectedCount = None
        warnings.append("The first line should be the number of students.")
    for lineNumber, line in enumerate(lines[1:], start=2):
        parts = [part.strip() for part in line.split(",")]
        if len(parts) != 6:
            warnings.append(f"Line {lineNumber}: expected 6 values, found {len(parts)}. Skipped.")
            continue
        try:
            marks, exam = [int(part) for part in parts[2:5]], int(parts[5])
        except ValueError:
            warnings.append(f"Line {lineNumber}: marks must be whole numbers. Skipped.")
            continue
        if not all(0 <= mark <= COURSEWORK_MAX for mark in marks) or not 0 <= exam <= EXAM_MAX:
            warnings.append(f"Line {lineNumber}: a mark is out of range. Skipped.")
            continue
        students.append(Student(parts[0], parts[1], marks, exam))
    if expectedCount is not None and expectedCount != len(students):
        warnings.append(f"The file says {expectedCount} students but {len(students)} were loaded.")
    return students, warnings

BLOB_STYLES = [(2.7, 0.045, 3, 0.9), (2.5, 0.05, 2, 0.3), (2.9, 0.04, 3, 3.5)]


class CloudButton(tk.Canvas): # start custom CloudButton class definition
    HOVER_LIFT = 4
    PRESS_SINK = 2
    created = 0

    def __init__(self, parent, text, command, width, height, fill, hoverFill, textColour, shadowColour, font):
        self.base = parent.cget("bg")
        super().__init__(parent, width=width, height=height, bg=self.base, highlightthickness=0, bd=0, cursor="hand2")
        self.command, self.buttonState, self.pressed, self.faceOffset = command, "normal", False, 0
        fade = lambda colour, amount: self.mix(colour, self.base, amount)
        self.colours = {
            "normal": (fill, textColour, shadowColour),
            "hover": (hoverFill, textColour, fade(shadowColour, 0.35)),
            "disabled": (fade(fill, 0.6), fade(textColour, 0.4), fade(shadowColour, 0.7)),
        }
        x, y = width / 2, height - 9
        self.shadowRings = [
            self.create_oval(x - width * 0.42 * k, y - 6 * k, x + width * 0.42 * k, y + 6 * k, outline="")
            for k in (1 - i * 0.12 for i in range(7))
        ]
        roundness, wobble, lobes, turn = BLOB_STYLES[CloudButton.created % 3]
        CloudButton.created += 1
        raw = []
        for i in range(32):   # generate smooth organic blob curves using sine wave maths
            angle = 2 * math.pi * i / 32
            radius = 1 + wobble * math.sin(lobes * angle + turn)
            raw.append([math.copysign(abs(f(angle)) ** (2 / roundness), f(angle)) * radius for f in (math.cos, math.sin)])
        xs, ys = zip(*raw)
        blobHeight = height - 24
        points = [
            value for px, py in raw for value in (
                3 + (px - min(xs)) / (max(xs) - min(xs)) * (width - 6),
                4 + (py - min(ys)) / (max(ys) - min(ys)) * blobHeight)
        ]
        self.create_polygon(points, smooth=True, splinesteps=30, outline="", tags=("cloud", "face"))
        self.create_text(width / 2, 4 + blobHeight / 2, text=text, font=font, tags=("label", "face"))
        self.refresh("normal")
        self.bind("<Enter>", self.onEnter)
        self.bind("<Leave>", self.onLeave)
        self.bind("<ButtonPress-1>", self.onPress)
        self.bind("<ButtonRelease-1>", self.onRelease)

    def mix(self, colour1, colour2, amount):
        rgb = lambda colour: [v // 256 for v in self.winfo_rgb(colour)] # inline colour mixing using lambda function
        return "#%02x%02x%02x" % tuple(round(a + (b - a) * amount) for a, b in zip(rgb(colour1), rgb(colour2)))

    def refresh(self, mode):
        fill, textColour, shadow = self.colours["disabled" if self.buttonState == "disabled" else mode]
        self.itemconfigure("cloud", fill=fill)
        self.itemconfigure("label", fill=textColour)
        for i, ring in enumerate(self.shadowRings):
            self.itemconfigure(ring, fill=self.mix(self.base, shadow, 0.9 * (i + 1) / 7))

    def shift(self, target):
        self.move("face", 0, target - self.faceOffset)
        self.faceOffset = target

    def onEnter(self, event):     # handle mouse enter event
        if self.buttonState == "normal":
            self.refresh("hover")
            self.shift(-self.HOVER_LIFT)

    def onLeave(self, event):     # handle mouse leave event
        self.refresh("normal")
        self.shift(0)

    def onPress(self, event):     # handle mouse press event
        if self.buttonState == "normal":
            self.pressed = True
            self.shift(self.PRESS_SINK)

    def onRelease(self, event):   # handle mouse release event
        if not self.pressed:
            return
        self.pressed = False
        inside = 0 <= event.x <= int(self.cget("width")) and 0 <= event.y <= int(self.cget("height"))
        self.refresh("hover" if inside else "normal")
        self.shift(-self.HOVER_LIFT if inside else 0)
        if inside:
            self.command()

    def configure(self, cnf=None, **kwargs):  # configure button options
        if "text" in kwargs:
            self.itemconfigure("label", text=kwargs.pop("text"))
        if "state" in kwargs:
            self.buttonState = kwargs.pop("state")
            self.shift(0)
            self.refresh("normal")
            super().configure(cursor="hand2" if self.buttonState == "normal" else "arrow")
        if cnf or kwargs:
            return super().configure(cnf, **kwargs)

    config = configure


def saveStudents(filename, students):  # function to write all student records back to the text file
    with open(filename, "w", encoding="utf-8") as file:
        file.write(str(len(students)) + "\n")
        for s in students:
            marks = ",".join(str(mark) for mark in s.courseworkMarks)
            file.write(f"{s.code},{s.name},{marks},{s.examMark}\n")


class StudentManagerApp:  # main GUI application class for student manager
    def __init__(self, root, students):
        self.root, self.students = root, students
        self.sortColumn, self.sortReverse, self.rowStudents = None, False, {}
        root.title("Student Manager")
        root.geometry("1100x800")
        root.minsize(900, 780)
        root.configure(bg=PINK)
        self.setIcon()
        self.buildWidgets()
        self.showWelcome()

    def setIcon(self):  # draw a small pink and black icon and use it for the window
        self.icon = tk.PhotoImage(width=32, height=32)
        self.icon.put(BLACK, to=(0, 0, 32, 32))
        for x in range(32):
            for y in range(32):
                if (x - 16) ** 2 + (y - 16) ** 2 <= 12 ** 2:
                    self.icon.put(PINK, (x, y))
        self.root.iconphoto(True, self.icon)

    def buildWidgets(self): # build main window layout and widgets
        self.setupStyles()
        header = tk.Frame(self.root, bg=BLACK)
        header.pack(fill="x")
        tk.Label(header, text="Student Manager", font=(FONT, 22, "bold"), bg=BLACK, fg=PINK).pack(pady=12)
        body = tk.Frame(self.root, bg=PINK)
        body.pack(fill="both", expand=True)
        sidebar = tk.Frame(body, bg=PINK_DARK, width=285)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        self.makeButton(sidebar, "✖ Quit", self.root.destroy).pack(side="bottom", pady=(0, 6))
        tk.Label(sidebar, text="MENU", font=(FONT, 13, "bold"), bg=PINK_DARK, fg=CHARCOAL).pack(pady=(10, 4))
        self.makeButton(sidebar, "☰ 1. View all records", self.viewAllRecords).pack(pady=3)
        tk.Label(sidebar, text="Select or type a name / ID:", font=(FONT, 10), bg=PINK_DARK,
                 fg=TEXT_COLOUR).pack(anchor="w", padx=18, pady=(8, 2))
        self.studentChoice = ttk.Combobox(sidebar, font=(FONT, 11),
                                          values=[f"{s.code} - {s.name}" for s in self.students])
        self.studentChoice.pack(fill="x", padx=18)
        self.studentChoice.bind("<Return>", lambda event: self.viewIndividual())
        self.makeButton(sidebar, "☺ 2. View individual record", self.viewIndividual).pack(pady=3)
        self.makeButton(sidebar, "▲ 3. Highest total score", self.showHighest).pack(pady=3)
        self.makeButton(sidebar, "▼ 4. Lowest total score", self.showLowest).pack(pady=3)
        self.makeButton(sidebar, "⇅ 5. Sort student records", self.sortRecords).pack(pady=3)
        self.makeButton(sidebar, "✚ 6. Add a student record", self.addStudent).pack(pady=3)
        self.makeButton(sidebar, "✘ 7. Delete a student record", self.deleteStudent).pack(pady=3)
        self.makeButton(sidebar, "✎ 8. Update a student record", self.updateStudent).pack(pady=3)
        self.outputFrame = tk.Frame(body, bg=PINK)
        self.outputFrame.pack(side="left", fill="both", expand=True, padx=15, pady=15)
        self.statusLabel = tk.Label(self.outputFrame, text="", font=(FONT, 11, "bold"), bg=PINK, fg=PINK)
        self.statusLabel.pack(side="bottom", anchor="w")
        self.textFrame = tk.Frame(self.outputFrame, bg=PINK)
        scrollbar = tk.Scrollbar(self.textFrame)
        scrollbar.pack(side="right", fill="y")
        self.output = tk.Text(self.textFrame, wrap="word", font=(MONO_FONT, 11), bg=ROW_EVEN, fg=TEXT_COLOUR,
                              relief="solid", bd=1, highlightthickness=0, padx=12, pady=10,
                              yscrollcommand=scrollbar.set, state="disabled")
        self.output.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.output.yview)
        for tag, font, colour in (("title", (FONT, 16, "bold"), BLACK),
                                  ("heading", (MONO_FONT, 11, "bold"), BLACK),
                                  ("summary", (MONO_FONT, 11, "bold"), CHARCOAL)):
            self.output.tag_configure(tag, font=font, foreground=colour)
        self.output.tag_configure("error", foreground=FAIL_TEXT)
        self.buildTablePanel()

    def buildTablePanel(self): # vuild tabletree view panel view
        self.tableFrame = tk.Frame(self.outputFrame, bg=PINK)
        tk.Label(self.tableFrame, text="All Student Records", font=(FONT, 16, "bold"), bg=PINK,
                 fg=BLACK).pack(anchor="w", pady=(0, 8))
        summaryFrame = tk.Frame(self.tableFrame, bg=BLACK)
        summaryFrame.pack(side="bottom", fill="x", pady=(10, 0))
        self.summaryLabel = tk.Label(summaryFrame, text="", font=(FONT, 12, "bold"), bg=BLACK, fg=PINK, pady=8)
        self.summaryLabel.pack()
        tk.Label(self.tableFrame, text="Click a column heading to sort  |  Double-click a student to open their full record",
                 font=(FONT, 10), bg=PINK, fg=CHARCOAL).pack(side="bottom", anchor="w", pady=(6, 0))
        tableHolder = tk.Frame(self.tableFrame, bg=PINK)
        tableHolder.pack(fill="both", expand=True)
        tableScroll = tk.Scrollbar(tableHolder)
        tableScroll.pack(side="right", fill="y")
        self.table = ttk.Treeview(tableHolder, style="Students.Treeview", show="headings",
                                  columns=[column[0] for column in TABLE_COLUMNS],
                                  selectmode="browse", yscrollcommand=tableScroll.set)
        self.table.pack(side="left", fill="both", expand=True)
        tableScroll.config(command=self.table.yview)
        for columnId, heading, width, align in TABLE_COLUMNS:
            self.table.column(columnId, width=width, minwidth=width, anchor=align, stretch=columnId == "name")
        self.setHeadings()
        self.table.tag_configure("even", background=ROW_EVEN)
        self.table.tag_configure("odd", background=ROW_ODD)
        self.table.tag_configure("fail", foreground=FAIL_TEXT)
        self.table.bind("<Double-1>", self.openSelectedStudent)

    def setupStyles(self): # configure ttk treeview styling
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure("Students.Treeview", background=ROW_EVEN, fieldbackground=ROW_EVEN, foreground=TEXT_COLOUR,
                        font=(FONT, 11), rowheight=32, borderwidth=1, relief="solid")
        style.map("Students.Treeview", background=[("selected", BLACK)], foreground=[("selected", PINK)])
        style.configure("Students.Treeview.Heading", background=BLACK, foreground=PINK,
                        font=(FONT, 11, "bold"), relief="flat", padding=8)
        style.map("Students.Treeview.Heading", background=[("active", CHARCOAL)])

    def makeButton(self, parent, text, command, height=58):
        return CloudButton(parent, text, command, 255, height, BLACK, CHARCOAL, PINK, "#9C5A68", (FONT, 12, "bold"))
    def clearOutput(self): # clear text output panel
        self.tableFrame.pack_forget()
        self.textFrame.pack(fill="both", expand=True)
        self.output.config(state="normal")
        self.output.delete("1.0", tk.END)
        self.output.config(state="disabled")

    def write(self, text, tag=None):
        self.output.config(state="normal")
        self.output.insert(tk.END, text, tag)
        self.output.config(state="disabled")

    def showStatus(self, message):  # show a message that fades away after a moment
        self.statusLabel.config(text=message)
        self.fadeStep(0)

    def fadeStep(self, step):  # step through the colours to fade the message out
        shades = [BLACK, CHARCOAL, "#7A5A62", "#B89AA2", "#E0C8CE", PINK]
        self.statusLabel.config(fg=shades[step])
        if step < len(shades) - 1:
            self.root.after(1500 if step == 0 else 300, self.fadeStep, step + 1)

    def showWelcome(self):  # display welcome message on startup
        self.clearOutput()
        self.write("Welcome!\n\n", "title")
        self.typeText(f"{len(self.students)} student records loaded.\nChoose an option from the menu on the left.")

    def typeText(self, text, index=0):  # type the text out one letter at a time
        if index < len(text):
            self.write(text[index])
            self.root.after(25, self.typeText, text, index + 1)

    def viewAllRecords(self): # display all studentrecords on table view
        if not self.students:
            self.clearOutput()
            self.write("No student records are loaded.", "error")
            return
        self.textFrame.pack_forget()
        self.tableFrame.pack(fill="both", expand=True)
        self.populateTable()
        average = sum(s.percentage for s in self.students) / len(self.students)
        counts = Counter(s.grade for s in self.students)
        breakdown = "  ".join(f"{grade}: {counts[grade]}" for grade in "ABCDF")
        self.summaryLabel.config(
            text=f"Class size: {len(self.students)}     |     Average: {average:.1f}%     |     {breakdown}")

    def populateTable(self): # populate table rows with student data
        students = self.students
        if self.sortColumn:
            students = sorted(students, key=SORT_KEYS[self.sortColumn], reverse=self.sortReverse)
        self.table.delete(*self.table.get_children())
        self.rowStudents = {}
        for index, s in enumerate(students):
            tags = ["odd" if index % 2 else "even"] + (["fail"] if s.grade == "F" else [])
            rowId = self.table.insert("", tk.END, tags=tags, values=(
                s.name, s.code, f"{s.courseworkTotal} / {COURSEWORK_TOTAL}", f"{s.examMark} / {EXAM_MAX}",
                f"{s.percentage:.1f}%", s.grade))
            self.rowStudents[rowId] = s

    def setHeadings(self):
        for columnId, heading, width, align in TABLE_COLUMNS:
            arrow = ("  \u25BC" if self.sortReverse else "  \u25B2") if columnId == self.sortColumn else ""
            self.table.heading(columnId, text=heading + arrow, command=lambda column=columnId: self.sortBy(column))

    def sortBy(self, column): # handle sorting when clicking column headers
        self.sortReverse = not self.sortReverse if self.sortColumn == column else False
        self.sortColumn = column
        self.populateTable()
        self.setHeadings()

    def openSelectedStudent(self, event=None): # open individual record on double click
        student = self.rowStudents.get(self.table.focus())
        if student:
            self.studentChoice.set(f"{student.code} - {student.name}")
            self.viewIndividual()

    def findStudents(self, searchText): # search helper function by id or name
        search = searchText.strip().lower()
        if not search:
            return []
        for s in self.students:
            if search in (s.code.lower(), f"{s.code} - {s.name}".lower()):
                return [s]
        return [s for s in self.students if search in s.name.lower()]

    def viewIndividual(self): # view selected individual student details
        text = self.studentChoice.get()
        matches = self.findStudents(text)
        self.clearOutput()
        if not text.strip():
            self.write("Please select or type a student name or ID first.", "error")
        elif not matches:
            self.write(f"No student found for '{text}'.", "error")
        else:
            self.write("Student Record\n\n", "title")
            self.writeStudents(matches)

    def writeStudents(self, students): # loop and write multiple student records
        for student in students:
            self.writeStudentDetails(student)
            self.write("\n")

    def writeStudentDetails(self, student): # format and write individual student stats
        self.write(f"{student.name}\n", "heading")
        rows = [("Student ID", student.code)]
        rows += [(f"Coursework mark {number}", f"{mark}/{COURSEWORK_MAX}")
                 for number, mark in enumerate(student.courseworkMarks, start=1)]
        rows += [("Coursework total", f"{student.courseworkTotal}/{COURSEWORK_TOTAL}"),
                 ("Exam mark", f"{student.examMark}/{EXAM_MAX}"),
                 ("Total score", f"{student.totalScore}/{TOTAL_MARKS}"),
                 ("Overall percentage", f"{student.percentage:.1f}%"),
                 ("Grade", student.grade)]
        for name, value in rows:
            self.write(f"  {name:<18}: {value}\n", "summary" if name == "Grade" else None)

    def showExtreme(self, title, pick):
        self.clearOutput()
        if not self.students:
            self.write("No student records are loaded.", "error")
            return
        target = pick(s.totalScore for s in self.students)
        self.write(f"{title}\n\n", "title")
        self.writeStudents([s for s in self.students if s.totalScore == target])

    def showHighest(self): # show student(s) with highest total score
        self.showExtreme("Highest Total Score", max)

    def showLowest(self): # show student(s) with lowest total score
        self.showExtreme("Lowest Total Score", min)

    def refreshChoices(self):  # update the dropdown list after the records change
        self.studentChoice["values"] = [f"{s.code} - {s.name}" for s in self.students]

    def sortRecords(self):  # option 5: sort records ascending or descending
        win = tk.Toplevel(self.root)
        win.title("Sort records")
        win.configure(bg=PINK)
        win.resizable(False, False)
        win.grab_set()
        keys = ["name", "code", "coursework", "exam", "percent", "grade"]
        tk.Label(win, text="Sort by:", font=(FONT, 11), bg=PINK).grid(row=0, column=0, padx=15, pady=10)
        fieldBox = ttk.Combobox(win, values=["Name", "ID", "Coursework", "Exam", "Percent", "Grade"], state="readonly")
        fieldBox.current(0)
        fieldBox.grid(row=0, column=1, padx=15, pady=10)
        tk.Label(win, text="Order:", font=(FONT, 11), bg=PINK).grid(row=1, column=0, padx=15, pady=10)
        orderBox = ttk.Combobox(win, values=["Ascending", "Descending"], state="readonly")
        orderBox.current(0)
        orderBox.grid(row=1, column=1, padx=15, pady=10)

        def apply():
            self.sortColumn = keys[fieldBox.current()]
            self.sortReverse = orderBox.current() == 1
            win.destroy()
            self.viewAllRecords()
            self.setHeadings()
            self.showStatus("Records sorted.")

        self.makeButton(win, "Sort", apply).grid(row=2, column=0, columnspan=2)

    def openForm(self, student=None):  # form used by both add (option 6) and update (option 8)
        form = tk.Toplevel(self.root)
        form.title("Update student" if student else "Add student")
        form.configure(bg=PINK)
        form.resizable(False, False)
        form.grab_set()
        labels = ["Student ID", "Name", "Coursework 1 (0-20)", "Coursework 2 (0-20)",
                  "Coursework 3 (0-20)", "Exam mark (0-100)"]
        entries = []
        for i, text in enumerate(labels):
            tk.Label(form, text=text, font=(FONT, 11), bg=PINK, fg=TEXT_COLOUR).grid(row=i, column=0, sticky="w", padx=15, pady=6)
            entry = tk.Entry(form, font=(FONT, 11), width=22)
            entry.grid(row=i, column=1, padx=15, pady=6)
            entries.append(entry)
        if student:  # fill the boxes with the current values when updating
            values = [student.code, student.name] + student.courseworkMarks + [student.examMark]
            for entry, value in zip(entries, values):
                entry.insert(0, value)

        def save():
            code = entries[0].get().strip()
            name = entries[1].get().strip()
            if code == "" or name == "" or "," in code or "," in name:
                messagebox.showerror("Invalid input", "ID and name cannot be empty or contain commas.", parent=form)
                return
            try:
                marks = [int(entries[i].get()) for i in (2, 3, 4)]
                exam = int(entries[5].get())
            except ValueError:
                messagebox.showerror("Invalid input", "Marks must be whole numbers.", parent=form)
                return
            if not all(0 <= mark <= COURSEWORK_MAX for mark in marks) or not 0 <= exam <= EXAM_MAX:
                messagebox.showerror("Invalid input", "A mark is out of range.", parent=form)
                return
            for other in self.students:
                if other.code == code and other is not student:
                    messagebox.showerror("Invalid input", "That student ID already exists.", parent=form)
                    return
            if student:
                student.code, student.name, student.courseworkMarks, student.examMark = code, name, marks, exam
                record = student
                message = "Record updated."
            else:
                record = Student(code, name, marks, exam)
                self.students.append(record)
                message = "Student added."
            saveStudents(DATA_FILE, self.students)
            self.refreshChoices()
            form.destroy()
            self.studentChoice.set(f"{record.code} - {record.name}")
            self.viewIndividual()
            self.showStatus(message)

        self.makeButton(form, "Save", save).grid(row=6, column=0, columnspan=2, pady=(5, 0))

    def addStudent(self):  # option 6: add a new student
        self.openForm()

    def pickStudent(self):  # helper to find the one student chosen in the dropdown
        text = self.studentChoice.get()
        matches = self.findStudents(text)
        if not text.strip():
            messagebox.showwarning("No selection", "Please select or type a student name or ID first.")
        elif not matches:
            messagebox.showwarning("Not found", f"No student found for '{text}'.")
        elif len(matches) > 1:
            messagebox.showwarning("Too many matches", "More than one student matches. Please type the student ID.")
        else:
            return matches[0]
        return None

    def deleteStudent(self):  # option 7: delete a student and update the file
        student = self.pickStudent()
        if student and messagebox.askyesno("Confirm delete", f"Delete {student.name} ({student.code})?"):
            self.students.remove(student)
            saveStudents(DATA_FILE, self.students)
            self.refreshChoices()
            self.studentChoice.set("")
            self.viewAllRecords()
            self.showStatus("Student deleted.")

    def updateStudent(self):  # option 8: update a student's details
        student = self.pickStudent()
        if student:
            self.openForm(student)


def main(): # main entry point to load data and run app
    root = tk.Tk()
    students = []
    try:
        students, warnings = loadStudents(DATA_FILE)
        if warnings:
            messagebox.showwarning("Data file notice", "\n".join(warnings))
    except FileNotFoundError:
        messagebox.showerror("File not found",
                             f"Could not find studentMarks.txt.\n\nExpected location:\n{DATA_FILE}")
    StudentManagerApp(root, students)
    root.mainloop()


if __name__ == "__main__":  # run main function if executed directly
    main()