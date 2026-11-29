import random # import random for generating question numbers
import tkinter as tk # import tkinter for window and widget creation
from tkinter import messagebox

DARK_GREEN = "#1B3A2A" # window background
OLIVE = "#556B2F" # dark olive green for buttons and panels
OLIVE_LIGHT = "#6E8B3D" # lighter olive used when the mouse is over a button
PANEL_COLOUR = "#2D5A3D" # mid green for the level and score boxes
CREAM = "#F1F0E4" # text colour
CORRECT_COLOUR = "#B5E48C"
WRONG_COLOUR = "#F4A28C"
FONT = "Century Gothic"

TOTAL_QUESTIONS = 10 # set total questions per quiz session to 10
DIFFICULTIES = {"Easy": (1, 9), "Moderate": (10, 99), "Advanced": (1000, 9999)} # number ranges for each difficulty level
GRADES = ((90, "A+"), (80, "A"), (70, "B"), (60, "C"), (50, "D"), (0, "F"))


def label(parent, text="", size=12, bold=False, colour=CREAM, **options): # helper function to quickly make styled labels
    font = (FONT, size, "bold") if bold else (FONT, size)
    return tk.Label(parent, text=text, font=font, fg=colour, bg=DARK_GREEN, **options)


def roundedRect(canvas, x1, y1, x2, y2, radius, **options): # draw a rectangle with soft rounded corners
    points = [x1 + radius, y1, x2 - radius, y1, x2, y1, x2, y1 + radius,
              x2, y2 - radius, x2, y2, x2 - radius, y2, x1 + radius, y2,
              x1, y2, x1, y2 - radius, x1, y1 + radius, x1, y1]
    return canvas.create_polygon(points, smooth=True, **options)

def drawShapes(canvas): # draw abstract shapes for the menu banner
    canvas.create_oval(-40, -50, 100, 80, fill=OLIVE, outline="")
    canvas.create_oval(340, 80, 460, 200, fill=PANEL_COLOUR, outline="")
    canvas.create_polygon(310, 0, 400, 0, 400, 80, fill=OLIVE_LIGHT, outline="")
    canvas.create_oval(18, 112, 46, 140, outline=OLIVE_LIGHT, width=3)
    canvas.create_polygon(372, 98, 386, 112, 372, 126, 358, 112, fill=OLIVE, outline="")
    roundedRect(canvas, 150, 134, 250, 142, 4, fill=OLIVE, outline="")


class RoundBox(tk.Canvas): # a box with rounded corners and text in the middle
    def __init__(self, parent, text, width, height, fill, font, radius=22):
        super().__init__(parent, width=width, height=height, bg=parent.cget("bg"), highlightthickness=0, bd=0)
        self.shape = roundedRect(self, 2, 2, width - 2, height - 2, radius, fill=fill, outline="")
        self.textItem = self.create_text(width / 2, height / 2, text=text, font=font, fill=CREAM, width=width - 20, justify="center")

    def setText(self, text): # change the text inside the box
        self.itemconfigure(self.textItem, text=text)


class RoundButton(RoundBox): # a rounded box that can be clicked
    def __init__(self, parent, text, command, width=340, height=60):
        super().__init__(parent, text, width, height, OLIVE, (FONT, 13, "bold"))
        self.command = command
        self.configure(cursor="hand2")
        self.bind("<Enter>", lambda event: self.itemconfigure(self.shape, fill=OLIVE_LIGHT)) # lighter colour on hover
        self.bind("<Leave>", lambda event: self.itemconfigure(self.shape, fill=OLIVE))
        self.bind("<ButtonRelease-1>", lambda event: self.command())


class MathsQuiz: # main mathsquiz application class
    def __init__(self, root):
        self.root = root
        root.title("Maths Quiz")
        root.geometry("520x640")
        root.configure(bg=DARK_GREEN)
        root.resizable(False, False)
        self.setIcon()
        self.difficulty = None
        self.score = self.questionNumber = self.correctAnswer = 0
        self.attempt, self.awaitingNext = 1, False
        self.container = tk.Frame(root, bg=DARK_GREEN)
        self.container.pack(fill="both", expand=True, padx=30, pady=20)
        self.displayMenu()

    def setIcon(self): # draw a small dark green icon with an olive circle and a cream plus sign
        self.icon = tk.PhotoImage(width=32, height=32)
        self.icon.put(DARK_GREEN, to=(0, 0, 32, 32))
        for x in range(32):
            for y in range(32):
                if (x - 16) ** 2 + (y - 16) ** 2 <= 14 ** 2:
                    self.icon.put(OLIVE, (x, y))
        self.icon.put(CREAM, to=(14, 8, 18, 24))
        self.icon.put(CREAM, to=(8, 14, 24, 18))
        self.root.iconphoto(True, self.icon)

    def clearScreen(self): # clear old screen widgets before switching views
        self.root.unbind("<Return>")
        for widget in self.container.winfo_children():
            widget.destroy()

    def displayMenu(self): # build and display difficulty selection menu
        self.clearScreen()
        header = tk.Canvas(self.container, width=400, height=150, bg=DARK_GREEN, highlightthickness=0)
        header.pack(pady=(10, 10))
        drawShapes(header)
        header.create_text(200, 62, text="Maths Quiz", font=(FONT, 30, "bold"), fill=CREAM)
        header.create_text(200, 105, text="Choose a difficulty to begin", font=(FONT, 14), fill=CREAM)
        for level, text in (("Easy", "Easy  (single-digit numbers)"),
                            ("Moderate", "Moderate  (double-digit numbers)"),
                            ("Advanced", "Advanced  (4-digit numbers)")):
            RoundButton(self.container, text, lambda level=level: self.startQuiz(level)).pack(pady=7)
        RoundButton(self.container, "Quit", self.root.destroy).pack(pady=(20, 7))
        label(self.container, "10 points first try  |  5 points second try", 10).pack(side="bottom", pady=10)

    def startQuiz(self, difficulty):
        self.difficulty = difficulty
        self.score = self.questionNumber = 0
        self.buildQuizScreen()
        self.displayProblem()

    def buildQuizScreen(self): # setup the quiz question screen layout
        self.clearScreen()
        topBar = tk.Frame(self.container, bg=DARK_GREEN)
        topBar.pack(fill="x")
        RoundBox(topBar, f"Level: {self.difficulty}", 170, 44, PANEL_COLOUR, (FONT, 12, "bold"), 18).pack(side="left")
        self.scoreBox = RoundBox(topBar, "Score: 0", 170, 44, PANEL_COLOUR, (FONT, 12, "bold"), 18)
        self.scoreBox.pack(side="right")
        self.progressLabel = label(self.container, "", 12)
        self.progressLabel.pack(pady=(15, 5))
        self.problemBox = RoundBox(self.container, "", 400, 110, OLIVE, (FONT, 32, "bold"), 30)
        self.problemBox.pack(pady=10)
        self.attemptLabel = label(self.container, "", 11)
        self.attemptLabel.pack()
        entryBox = tk.Canvas(self.container, width=230, height=60, bg=DARK_GREEN, highlightthickness=0) # rounded box that holds the entry
        entryBox.pack(pady=10)
        roundedRect(entryBox, 2, 2, 228, 58, 24, fill=CREAM, outline="")
        self.answerEntry = tk.Entry(entryBox, font=(FONT, 22), justify="center", width=9, bd=0, highlightthickness=0,
                                    bg=CREAM, fg=DARK_GREEN, disabledbackground=CREAM, disabledforeground=DARK_GREEN)
        entryBox.create_window(115, 30, window=self.answerEntry)
        self.feedbackLabel = label(self.container, "", 13, True, wraplength=400, height=2)
        self.feedbackLabel.pack(pady=5)
        self.submitButton = RoundButton(self.container, "Submit", self.submitAnswer, 240, 60)
        self.submitButton.pack(pady=5)
        self.root.bind("<Return>", self.submitAnswer) # press enter to submit

    def displayProblem(self):
        self.questionNumber += 1
        self.attempt, self.awaitingNext = 1, False
        low, high = DIFFICULTIES[self.difficulty]
        num1, num2 = random.randint(low, high), random.randint(low, high)
        operator = random.choice(["+", "-"])
        self.correctAnswer = num1 + num2 if operator == "+" else num1 - num2
        self.problemBox.setText(f"{num1} {operator} {num2} =")
        self.progressLabel.config(text=f"Question {self.questionNumber} of {TOTAL_QUESTIONS}")
        self.attemptLabel.config(text="Attempt 1 of 2")
        self.feedbackLabel.config(text="")
        self.submitButton.setText("Submit")
        self.answerEntry.config(state="normal")
        self.answerEntry.delete(0, tk.END)
        self.answerEntry.focus_set()

    def submitAnswer(self, event=None): # check the answer and award points based on attempts
        if self.awaitingNext:
            if self.questionNumber < TOTAL_QUESTIONS:
                self.displayProblem()
            else:
                self.displayResults()
            return
        try:
            userAnswer = int(self.answerEntry.get().strip())
        except ValueError:
            self.feedbackLabel.config(text="Please enter a whole number.", fg=WRONG_COLOUR)
            return
        if userAnswer == self.correctAnswer:
            points = 10 if self.attempt == 1 else 5
            self.score += points
            self.feedbackLabel.config(text=f"Correct!  +{points} points", fg=CORRECT_COLOUR)
            self.finishQuestion()
        elif self.attempt == 1:
            self.attempt = 2
            self.attemptLabel.config(text="Attempt 2 of 2")
            self.feedbackLabel.config(text="Not quite - have another go!", fg=WRONG_COLOUR)
            self.answerEntry.delete(0, tk.END)
        else:
            self.feedbackLabel.config(text=f"Wrong. The answer was {self.correctAnswer}.", fg=WRONG_COLOUR)
            self.finishQuestion()

    def finishQuestion(self):
        self.scoreBox.setText(f"Score: {self.score}")
        self.awaitingNext = True
        self.answerEntry.config(state="disabled")
        self.submitButton.setText("Next Question" if self.questionNumber < TOTAL_QUESTIONS else "See Results")

    def getGrade(self): # work out the final letter grade from the score
        return next(grade for cutoff, grade in GRADES if self.score >= cutoff)

    def displayResults(self): # display the final result
        self.clearScreen()
        grade = self.getGrade()
        label(self.container, "Quiz Complete!", 28, True).pack(pady=(50, 20))
        RoundBox(self.container, f"Final score: {self.score} / 100\nGrade: {grade}", 400, 150, OLIVE, (FONT, 24, "bold"), 30).pack(pady=10)
        label(self.container, f"Difficulty: {self.difficulty}", 12).pack(pady=10)
        self.root.update_idletasks()
        if messagebox.askyesno("Play again?", f"You scored {self.score}/100 (grade {grade}).\n\nWould you like to play again?"):
            self.displayMenu()
        else:
            self.root.destroy()


def main(): # create the window and start the app
    root = tk.Tk()
    MathsQuiz(root)
    root.mainloop()


if __name__ == "__main__":
    main()