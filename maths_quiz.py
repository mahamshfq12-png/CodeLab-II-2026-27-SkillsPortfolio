import math # import math module for calculations
import random # import random for generating question numbers
import tkinter as tk # import tkinter for window and widget creation
from tkinter import messagebox

BG_COLOUR = "#D9DCD9"
PANEL_COLOUR = "#F1F2F1" # define panel container and text theme colors
TEXT_COLOUR = "#1E2B22"
GREEN = "#1F4D2E"
GREEN_DARK = "#143320"
CORRECT_COLOUR = "#2E7D32"
WRONG_COLOUR = "#A0402D"
FONT = "Trebuchet MS"

TOTAL_QUESTIONS = 10 # set total questions per quiz session to 10
DIFFICULTIES = {"Easy": (1, 9), "Moderate": (10, 99), "Advanced": (1000, 9999)} # configure number range dictionaries for each difficulty level
GRADES = ((90, "A+"), (80, "A"), (70, "B"), (60, "C"), (50, "D"), (0, "F"))


def label(parent, text="", size=12, bold=False, fg=TEXT_COLOUR, bg=BG_COLOUR, **options): # helper function to quickly generate styled labels
    font = (FONT, size, "bold") if bold else (FONT, size)
    return tk.Label(parent, text=text, font=font, bg=bg, fg=fg, **options)


BLOB_STYLES = [(2.7, 0.045, 3, 0.9), (2.5, 0.05, 2, 0.3), (2.9, 0.04, 3, 3.5)]


class CloudButton(tk.Canvas): # start custom canvas CloudButton class definition
    HOVER_LIFT = 4
    PRESS_SINK = 2
    created = 0

    def __init__(self, parent, text, command, width, height, fill, hoverFill, textColour, shadowColour, font):
        self.base = parent.cget("bg")
        super().__init__(parent, width=width, height=height, bg=self.base, highlightthickness=0, bd=0, cursor="hand2")
        self.command, self.buttonState, self.pressed, self.faceOffset = command, "normal", False, 0
        fade = lambda colour, amount: self.mix(colour, self.base, amount) 
        self.colours = {   # map out color states for hover and click effects
            "normal": (fill, textColour, shadowColour),
            "hover": (hoverFill, textColour, fade(shadowColour, 0.35)),
            "disabled": (fade(fill, 0.6), fade(textColour, 0.4), fade(shadowColour, 0.7)),
        }
        x, y = width / 2, height - 9 
        self.shadowRings = [
            self.create_oval(x - width * 0.42 * k, y - 6 * k, x + width * 0.42 * k, y + 6 * k, outline="") # create ovals to render a layered drop shadow
            for k in (1 - i * 0.12 for i in range(7))
        ]
        roundness, wobble, lobes, turn = BLOB_STYLES[CloudButton.created % 3]
        CloudButton.created += 1
        raw = [] # compute math points to give buttons cloud shape
        for i in range(32):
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
        self.create_polygon(points, smooth=True, splinesteps=30, outline="", tags=("cloud", "face")) # draw cloud polygon shape on canvas
        self.create_text(width / 2, 4 + blobHeight / 2, text=text, font=font, tags=("label", "face"))
        self.refresh("normal")
        self.bind("<Enter>", self.onEnter)
        self.bind("<Leave>", self.onLeave)
        self.bind("<ButtonPress-1>", self.onPress)
        self.bind("<ButtonRelease-1>", self.onRelease)

    def mix(self, colour1, colour2, amount):
        rgb = lambda colour: [v // 256 for v in self.winfo_rgb(colour)]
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

    def onEnter(self, event): # handle mouse enter event
        if self.buttonState == "normal":
            self.refresh("hover")
            self.shift(-self.HOVER_LIFT)

    def onLeave(self, event): # handle mouse leave event
        self.refresh("normal")
        self.shift(0)

    def onPress(self, event): # handle mouse press event
        if self.buttonState == "normal":
            self.pressed = True
            self.shift(self.PRESS_SINK)

    def onRelease(self, event): # handle mouse release event
        if not self.pressed:
            return
        self.pressed = False
        inside = 0 <= event.x <= int(self.cget("width")) and 0 <= event.y <= int(self.cget("height"))
        self.refresh("hover" if inside else "normal")
        self.shift(-self.HOVER_LIFT if inside else 0)
        if inside:
            self.command()

    def configure(self, cnf=None, **kwargs):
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


class MathsQuiz: # main mathsquiz application class
    def __init__(self, root):
        self.root = root
        root.title("Maths Quiz")
        root.geometry("560x530") 
        root.configure(bg=BG_COLOUR)
        root.resizable(False, False)
        self.setIcon()
        self.difficulty = None
        self.score = self.questionNumber = self.correctAnswer = 0
        self.attempt, self.awaitingNext = 1, False
        self.container = tk.Frame(root, bg=BG_COLOUR)
        self.container.pack(fill="both", expand=True, padx=25, pady=20)
        self.displayMenu()

    def setIcon(self):  # draw a green icon with a white plus sign for the window
        self.icon = tk.PhotoImage(width=32, height=32)
        self.icon.put(GREEN, to=(0, 0, 32, 32))
        self.icon.put("white", to=(14, 6, 18, 26))
        self.icon.put("white", to=(6, 14, 26, 18))
        self.root.iconphoto(True, self.icon)

    def clearScreen(self): # clear old screen widgets before switching views
        self.root.unbind("<Return>")
        for widget in self.container.winfo_children():
            widget.destroy()

    def makeButton(self, parent, text, command, width=240, height=88):
        return CloudButton(parent, text, command, width, height, GREEN, GREEN_DARK, "white", "#4C5A50", (FONT, 13, "bold")) # build and display the difficulty selection menu

    def makePanel(self, **pack):
        panel = tk.Frame(self.container, bg=PANEL_COLOUR, highlightbackground=GREEN, highlightthickness=2)
        panel.pack(fill="x", ipady=15, **pack)
        return panel

    def say(self, text, colour):
        self.feedbackLabel.config(text=text, fg=colour)

    def displayMenu(self): # build and display Difficulty selection menu
        self.clearScreen()
        label(self.container, "Maths Quiz", 30, True, GREEN_DARK).pack(pady=(15, 5))
        label(self.container, "Choose a difficulty to begin", 14).pack(pady=(0, 25))
        menu = tk.Frame(self.container, bg=BG_COLOUR)
        menu.pack()
        for level, text in (("Easy", "Easy  (single-digit numbers)"),
                            ("Moderate", "Moderate  (double-digit numbers)"), # setup the active quiz question screen layout
                            ("Advanced", "Advanced  (4-digit numbers)")):
            self.makeButton(menu, text, lambda level=level: self.startQuiz(level), 340, 98).pack()
        self.makeButton(menu, "Quit", self.root.destroy, 340, 70).pack()
        label(self.container, "10 questions  |  10 points first try  |  5 points second try", 10,
              fg=GREEN_DARK).pack(side="bottom", pady=10)

    def startQuiz(self, difficulty):
        self.difficulty = difficulty
        self.score = self.questionNumber = 0
        self.buildQuizScreen()
        self.displayProblem()

    def buildQuizScreen(self): # setup the active quiz question screen layout
        self.clearScreen()
        topBar = tk.Frame(self.container, bg=BG_COLOUR)
        topBar.pack(fill="x")
        label(topBar, f"Level: {self.difficulty}", 12, True, GREEN_DARK).pack(side="left")
        self.scoreLabel = label(topBar, "Score: 0", 12, True, GREEN_DARK)
        self.scoreLabel.pack(side="right") # bind the enter key so users can press return to submit
        self.progressLabel = label(topBar)
        self.progressLabel.pack()
        panel = self.makePanel(pady=25)
        self.problemLabel = label(panel, size=34, bold=True, bg=PANEL_COLOUR)
        self.problemLabel.pack(pady=10)
        self.attemptLabel = label(panel, size=11, fg=GREEN_DARK, bg=PANEL_COLOUR)
        self.attemptLabel.pack() # check user answer and award points based on attempt count
        self.answerEntry = tk.Entry(self.container, font=(FONT, 22), justify="center", width=10,
                                    bg="white", fg=TEXT_COLOUR, relief="solid", bd=1)
        self.answerEntry.pack(pady=5)
        self.feedbackLabel = label(self.container, size=13, bold=True, wraplength=480, height=2)
        self.feedbackLabel.pack(pady=5)
        self.submitButton = self.makeButton(self.container, "Submit", self.submitAnswer, 230, 88)
        self.submitButton.pack(pady=5)
        self.root.bind("<Return>", self.submitAnswer) # bind the enter key so users can press return to submit

    def randomInt(self):
        return random.randint(*DIFFICULTIES[self.difficulty])

    def decideOperation(self):
        return random.choice(["+", "-"])

    def displayProblem(self):
        self.questionNumber += 1
        self.attempt, self.awaitingNext = 1, False
        num1, num2, operator = self.randomInt(), self.randomInt(), self.decideOperation()
        self.correctAnswer = num1 + num2 if operator == "+" else num1 - num2
        self.problemLabel.config(text=f"{num1} {operator} {num2} =")
        self.progressLabel.config(text=f"Question {self.questionNumber} of {TOTAL_QUESTIONS}")
        self.attemptLabel.config(text="Attempt 1 of 2")
        self.feedbackLabel.config(text="")
        self.submitButton.config(text="Submit") # calculate final letter grade based on total score
        self.answerEntry.config(state="normal")
        self.answerEntry.delete(0, tk.END)
        self.answerEntry.focus_set()

    def isCorrect(self, userAnswer):
        return userAnswer == self.correctAnswer

    def submitAnswer(self, event=None): # check user answer and award points based on user attempts
        if self.awaitingNext:
            if self.questionNumber < TOTAL_QUESTIONS:
                self.displayProblem()
            else:
                self.displayResults()
            return
        try:
            userAnswer = int(self.answerEntry.get().strip())
        except ValueError:
            self.say("Please enter a whole number.", WRONG_COLOUR)
            return
        if self.isCorrect(userAnswer): 
            points = 10 if self.attempt == 1 else 5
            self.score += points
            self.say(f"Correct!  +{points} points", CORRECT_COLOUR)
            self.finishQuestion()
        elif self.attempt == 1:
            self.attempt = 2
            self.attemptLabel.config(text="Attempt 2 of 2")
            self.say("Not quite - have another go!", WRONG_COLOUR)
            self.answerEntry.delete(0, tk.END)
            self.answerEntry.focus_set()
        else:
            self.say(f"Wrong. The correct answer was {self.correctAnswer}.", WRONG_COLOUR)
            self.finishQuestion()

    def finishQuestion(self):
        self.scoreLabel.config(text=f"Score: {self.score}")
        self.awaitingNext = True
        self.answerEntry.config(state="disabled")
        self.submitButton.config(text="Next Question" if self.questionNumber < TOTAL_QUESTIONS else "See Results")

    def getGrade(self): # calculate final letter grade based on total score
        return next(grade for cutoff, grade in GRADES if self.score >= cutoff)

    def displayResults(self): # display the final result
        self.clearScreen()
        grade = self.getGrade()
        label(self.container, "Quiz Complete!", 28, True, GREEN_DARK).pack(pady=(20, 10))
        panel = self.makePanel(pady=15)
        label(panel, f"Final score: {self.score} / 100", 24, True, bg=PANEL_COLOUR).pack(pady=(10, 5))
        label(panel, f"Grade: {grade}", 36, True, GREEN, PANEL_COLOUR).pack(pady=5)
        label(panel, f"Difficulty: {self.difficulty}", 12, fg=GREEN_DARK, bg=PANEL_COLOUR).pack()
        self.root.update_idletasks()
        if messagebox.askyesno("Play again?", f"You scored {self.score}/100 (grade {grade}).\n\nWould you like to play again?"):
            self.displayMenu()
        else:
            self.root.destroy()


def main(): # initialize the root window and start the app
    root = tk.Tk()
    MathsQuiz(root)
    root.mainloop()


if __name__ == "__main__": 
    main()
