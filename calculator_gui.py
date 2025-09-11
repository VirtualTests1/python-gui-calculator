import tkinter as tk
import math
import re

#function to update expression in the entry field
def press(key):
    entry_text.set(entry_text.get() + str(key))

def sqrt(x):
    return x ** 0.5

def croot(x):
    return x ** (1/3)
#function to evaluate the final expression
def equal_press():
    try:
        expression = entry_text.get()
        expression = re.sub(r"√(\d+(\.\d+)?)", r"sqrt(\1)", expression)
        expression = re.sub(r"∛(\d+(\.\d+)?)", r"croot(\1)", expression)


        result = str(eval(expression))
        
        entry_text.set(result)
    except Exception as e:
        print("Error:", e)
        entry_text.set("Error")

#function to clear the entry field
def clear():
    entry_text.set("")


#create main window
root = tk.Tk()
root.title("Calculator")
root.geometry("300x400")

#entry widget to show the expression /result
entry_text= tk.StringVar()
entry = tk.Entry(root,textvariable=entry_text,font=("Arial",18),justify="right")
entry.grid(row=0, column=0, columnspan=4, ipady=8, padx=10, pady=10, sticky="nsew")

#button layout
buttons=[
    ('7',1,0),('8',1,1),('9',1,2),('/',1,3),
    ('4',2,0),('5',2,1),('6',2,2),('*',2,3),
    ('1',3,0),('2',3,1),('3',3,2),('-',3,3),
    ('0',4,0),('.',4,1),          ('+',4,3),
    ('%',5,0),('√',5,1),('∛',5,2),('//',5,3)
]

for (text,row,col) in buttons:
    btn = tk.Button(root,text=text, width=3,height=2,font =("Arial",14), command= lambda t=text :press(t))
    btn.grid(row=row,column=col, padx=5,pady=5, sticky="nsew")


#clear button
clear_btn =tk.Button(root,text="C",width=6,height=2,font =("Arial",14), command= clear)
clear_btn.grid(row=6,column=0,columnspan=2,padx=5,pady=5, sticky="nsew")

equal_btn =tk.Button(root, text="=",width=6,height=2,font =("Arial",14),command=equal_press)
equal_btn.grid(row=6,column=2,columnspan=2, padx=5,pady=5, sticky="nsew")

#make rows and columns expand equally
for i in range(7):
    root.rowconfigure(i,weight=1)
for j in range(5):
    root.columnconfigure(j,weight=1)

root.mainloop()