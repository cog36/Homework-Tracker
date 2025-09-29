from tkinter import *
from tkinter import ttk
import tkinter as tk
from tkcalendar import Calendar
import sqlite3
import re
import random
from tkinter import messagebox
import threading
import socket
import dns.resolver

#list of characters that must be included in password
specialchars = re.compile("[@_!#$%^&*()<>?/\|}{~:]")
numbers = re.compile("0123456789")

#runs the server program if it is not already open
try:
    with open("server.py") as file:
        exec(file.read())
except:
    pass

#creates the tables if they dont already exist
conn = sqlite3.connect("Homework Database")
c = conn.cursor()

c.execute('''CREATE TABLE IF NOT EXISTS Classes
            (classname TEXT,
            subject TEXT,
            teacherid INT,
            code TEXT,
            classid INT PRIMARY KEY)''')

c.execute('''CREATE TABLE IF NOT EXISTS Homework
            (taskname TEXT,
            teacherid INTEGER,
            classid INTEGER,
            description TEXT,
            due INT,
            taskid INT PRIMARY KEY)''')

c.execute('''CREATE TABLE IF NOT EXISTS Students
            (firstname TEXT,
            surname TEXT,
            email TEXT,
            password TEXT,
            studentid INTEGER PRIMARY KEY)''')

c.execute('''CREATE TABLE IF NOT EXISTS Teachers
            (firstname TEXT,
            surname TEXT,
            email TEXT,
            password TEXT,
            teacherid INTEGER PRIMARY KEY)''')

c.execute('''CREATE TABLE IF NOT EXISTS studenthomework
            (studentid INTEGER,
            taskid INTEGER,
            work TEXT,
            submitted TEXT,
            workid INTEGER PRIMARY KEY)''')

c.execute('''CREATE TABLE IF NOT EXISTS studentsinclass
            (studentid INTEGER,
            classid INTEGER)''')

conn.commit()
conn.close()

def mainmenu():
    #create the main menu
    menu = tk.Tk()
    menu.title("Menu")
    menu.geometry("200x175")
    menufrm = tk.Frame(menu, width = 30, height = 20)
    loginbtn = tk.Button(menu, text = "Login", padx=20, pady=10, command = lambda: [closewindow(menu), loginpage()])
    createbtn = tk.Button(menu, text = "Create Account", padx=20, pady=10, command = lambda: [closewindow(menu), create_account(menu)])
    quitbtn = tk.Button(menu, text = "Quit", padx=20, pady=10, command = quitapp)
    menufrm.pack()
    loginbtn.pack()
    createbtn.pack()
    quitbtn.pack()

def loginpage():
    #create the login page
    login = tk.Tk()
    login.geometry("180x180")
    login.title("Login")
    emaillbl = tk.Label(login, text = "Email:", padx = 40)
    emailent = tk.Entry(login)
    passwordlbl = tk.Label(login, text = "Password:")
    passwordent = tk.Entry(login, show = "*")
    roles = ("Student", "Teacher")
    option = tk.StringVar(login)
    option.set("Teacher")
    roleoption = tk.OptionMenu(login, option, *roles)
    loginbtn = tk.Button(login, text = "Login", padx = 20, pady = 7, command = lambda: checklogin(login, emailent, passwordent, option))
    backbtn = tk.Button(login, text = "Back", command = lambda: [closewindow(login), mainmenu()])
    emaillbl.pack()
    emailent.pack()
    passwordlbl.pack()
    passwordent.pack()
    roleoption.pack()
    loginbtn.pack()
    backbtn.pack()
    login.mainloop()

def closewindow(args):
    #closes whatever window is passed as an argument
    args.destroy()
    
def quitapp():
    #close the app
    exit()

def checklogin(login, emailent, passwordent, option):
    #checks the email and password correspond to an account
    logemail = emailent.get()
    logpassword = passwordent.get()
    logrole = option.get()
    conn = sqlite3.connect("Homework Database")
    c = conn.cursor()
    if logemail == "admin" and logpassword == "admin":
        login.destroy()
        adminhome()
        return
    elif logrole == ("Student"):
        c.execute("SELECT password FROM Students WHERE email = ?",(logemail,))
        dbpass = c.fetchone()
    elif logrole == ("Teacher"):
        c.execute("SELECT password FROM Teachers WHERE email = ?",(logemail,))
        dbpass = c.fetchone()
    #makes the user entered password have the same punctuation as the returned password
    if str(dbpass) == "('" + logpassword + "',)":
        #brings user to their respective homescreen
        if logrole == ("Student"):
            login.destroy()
            c.execute("SELECT studentid FROM Students WHERE email = ?",(logemail,))
            studentid = c.fetchone()
            studentid = studentid[0]
            studenthome(studentid)
        elif logrole == ("Teacher"):
            login.destroy()
            c.execute("SELECT teacherid FROM Teachers WHERE email = ?",(logemail,))
            teacherid = c.fetchone()
            teacherid = teacherid[0]
            teacherhome(login, logemail, teacherid)
        else:
            #admin menu
            pass
        conn.close()
        
    else:
        error = tk.Tk()
        error.title("Error")
        errorlbl = tk.Label(error, text = "Email or password is incorrect", fg="red")
        errorbtn = tk.Button(error, text = "Accept", command = lambda: closewindow(error))
        errorlbl.pack()
        errorbtn.pack()
    
def create_account(menu):
    #create the create account window
    createaccount = tk.Tk()
    createaccount.title("Create Account")
    firstnamelbl = tk.Label(createaccount, text = "Enter First Name:", padx = 40)
    firstnameent = tk.Entry(createaccount)
    surnamelbl = tk.Label(createaccount, text = "Enter Surname:")
    surnameent = tk.Entry(createaccount)
    emaillbl = tk.Label(createaccount, text = "Enter Email:")
    emailent = tk.Entry(createaccount)
    password1lbl = tk.Label(createaccount, text = "Enter Password")
    password1ent = tk.Entry(createaccount, show = "*")
    password2lbl = tk.Label(createaccount, text = "Re-enter Password")
    password2ent = tk.Entry(createaccount, show = "*")
    roles = ("Teacher", "Student")
    option = tk.StringVar(createaccount)
    option.set("Student")
    roleoption = tk.OptionMenu(createaccount, option, *roles)
    submitbtn = tk.Button(createaccount, text = "Submit", padx = 20, pady = 7, command = lambda: validateaccountdata(firstnameent, surnameent, emailent, password1ent, password2ent, createaccount, option, menu))
    backbtn = tk.Button(createaccount, text = "Back", command = lambda: [closewindow(createaccount), mainmenu()])
    firstnamelbl.pack()
    firstnameent.pack()
    surnamelbl.pack()
    surnameent.pack()
    emaillbl.pack()
    emailent.pack()
    password1lbl.pack()
    password1ent.pack()
    password2lbl.pack()
    password2ent.pack()
    roleoption.pack()
    submitbtn.pack()
    backbtn.pack()
    createaccount.mainloop()

def validateaccountdata(firstnameent, surnameent, emailent, password1ent, password2ent, createaccount, option, menu):
    #validate the information entered by the user
    firstname = firstnameent.get()
    surname = surnameent.get()
    email = emailent.get()
    password1 = password1ent.get()
    password2 = password2ent.get()
    role = option.get()
    conn = sqlite3.connect("Homework Database")
    c = conn.cursor()
    if role == "Student":
        c.execute("SELECT email FROM Students WHERE email = ?",(email,))
    elif role == "Teacher":
        c.execute("SELECT email FROM Teachers WHERE email = ?",(email,))
    checkuser = c.fetchone()
    #checks if email already exists
    try:
        temp = len(checkuser)
        duplicate = True
    except:
        duplicate = False
        
    if duplicate == True:
        #if email already exists
        messagebox.showerror("Error", "An email using this account already exists")
    elif not checkdomain(email):
        #checks if email domain exists
        messagebox.showerror("Error", "Invalid email")
    elif len(firstname)> 30:
        #if first name is too long
        messagebox.showerror("Error", "First name must be less than 30 characters")
    elif len(firstname)< 1:
        #if firstname is left blank
        messagebox.showerror("Error", "First name cannot be left blank")
    elif len(surname)> 30:
        #if surname is too long
        messagebox.showerror("Error", "Surname must be less than 30 characters")
    elif len(surname)< 1:
        #if surname is left blank
        messagebox.showerror("Error", "Surname cannot be left blank")
    elif len(password1)< 1:
        #if password is left empty
        messagebox.showerror("Error", "Password cannot be left blank")
    elif (specialchars.search(password1) == None) and (numbers.search(password1) == None):
        #if password doesn't contain a number or special character
        messagebox.showerror("Error", "Password must contain a number and a special character")
    elif (password1 != password2):
        #if passwords don't match
        messagebox.showerror("Error", "Passwords must match")
    else:
        #sets the true value of the password, calls the function to add details to database
        password = password1
        firstname = firstname.capitalize()
        surname = surname.capitalize()
        addaccountdata(firstname, surname, email, password, role, createaccount)
        mainmenu()
        conn.close()

def checkdomain(email):
    #gets just the domain of the email
    domain = email.split('@')[-1]

    try:
        #tries to resolve the domain using DNS
        dns.resolver.resolve(domain, 'MX')
        return True
    except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer):
        #if an error occurs the domain doesn't exist or can't be resolved
        print("Invalid Domain")
        return False
    except dns.exception.Timeout:
        #if the resolution times out
        print("Timeout")
        return False

def addaccountdata(firstname, surname, email, password, role, createaccount):
    #adds data to database, generates user ID
    unique = False
    studentid = ("1")
    teacherid = ("1")
    conn = sqlite3.connect("Homework Database")
    c = conn.cursor()
    if role == ("Student"):
        while not unique:
            studentid = str(studentid)
            c.execute("SELECT studentid FROM Students WHERE studentid = ?",(studentid,))
            uniquetest = c.fetchone()
            if uniquetest == None:
                unique = True
            else:
                studentid = int(studentid) + 1
                unique = False

        c.execute("INSERT INTO Students(firstname,surname,email,password,studentid) VALUES(?,?,?,?,?)", (firstname, surname, email, password, studentid))
                
    elif role == ("Teacher"):
        while not unique:
            teacherid = str(teacherid)
            c.execute("SELECT teacherid FROM Teachers WHERE teacherid = ?",(teacherid))
            uniquetest = c.fetchone()
            if uniquetest == None:
                unique = True
            else:
                teacherid = int(teacherid) + 1
                unique = False

        c.execute("INSERT INTO Teachers(firstname,surname,email,password,teacherid) VALUES(?,?,?,?,?)", (firstname, surname, email, password, teacherid))
                
    conn.commit()
    conn.close()

    createaccount.destroy()

def adminhome():
    #the home page of the admin account
    adminwin = tk.Tk()
    adminwin.title("Admin Home")
    userlbl = tk.Label(adminwin, text="Enter email of account you wish to edit")
    userent = tk.Entry(adminwin)
    roles = ("Student", "Teacher")
    option = tk.StringVar(adminwin)
    option.set("Teacher")
    roleoption = tk.OptionMenu(adminwin, option, *roles)
    selectbtn = tk.Button(adminwin, text="Select", command = lambda: validateuser(userent, option, adminwin))
    userlbl.pack()
    userent.pack()
    roleoption.pack()
    selectbtn.pack()
    logoutbtn = tk.Button(adminwin, text="Log Out", command = lambda: adminlogout(adminwin))
    logoutbtn.pack()
    adminwin.mainloop()


def adminlogout(adminwin):
    adminwin.destroy()
    mainmenu()

def validateuser(userent, option, adminwin):
    #validates the email the admin entered
    email = userent.get()
    role = option.get()
    conn = sqlite3.connect("Homework Database")
    c = conn.cursor()
    if role == "Student":
        c.execute("SELECT studentid FROM Students WHERE email = ?",(email,))
        usercheck = c.fetchall()
    elif role == "Teacher":
        c.execute("SELECT teacherid FROM Teachers WHERE email = ?",(email,))
        usercheck = c.fetchall()

    if usercheck == []:
        messagebox.showerror("Error", "Invalid email")
    else:
        usercheck = usercheck[0]
        usercheck = usercheck[0]
        edituser(usercheck, role, adminwin)
        conn.close()

def edituser(usercheck, role, adminwin):
    #opens the window to specify what is being editted on the account
    adminwin.destroy()
    editwin = tk.Tk()
    editwin.title("Edit Account")
    
    conn = sqlite3.connect("Homework Database")
    c = conn.cursor()
    if role == "Student":
        c.execute("SELECT firstname, surname, email, password, studentid FROM Students WHERE studentid = ?",(usercheck,))
    elif role == "Teacher":
        c.execute("SELECT firstname, surname, email, password, teacherid FROM Teachers WHERE teacherid = ?",(usercheck,))
    info = c.fetchall()
    info = info[0]
    firstname = info[0]
    surname = info[1]
    email = info[2]
    password = info[3]
    userid = info[4]

    firstnamelbl = tk.Label(editwin, text=(f"Firstname - {firstname}"))
    surnamelbl = tk.Label(editwin, text=(f"Surname - {surname}"))
    emaillbl = tk.Label(editwin, text=(f"Email -  {email}"))
    passwordlbl = tk.Label(editwin, text=(f"Password - {password}"))
    firstnamelbl.pack()
    surnamelbl.pack()
    emaillbl.pack()
    passwordlbl.pack()

    fieldlbl = tk.Label(editwin, text="Select the field you wish to update")
    fieldlbl.pack()

    fields = ("firstname", "surname", "email", "password")
    option = tk.StringVar(editwin)
    option.set("firstname")
    fieldoption = tk.OptionMenu(editwin, option, *fields)
    fieldoption.pack()

    entrylbl = tk.Label(editwin, text="What do you want to change the contents of that field to?")
    entrylbl.pack()
    fieldent = tk.Entry(editwin)
    fieldent.pack()

    submitbtn = tk.Button(editwin, text="Submit", command = lambda: validateuseredit(fieldent, option, userid, role, editwin))
    submitbtn.pack()

    backbtn = tk.Button(editwin, text = "Back", command = lambda: [closewindow(editwin),adminhome()])
    backbtn.pack()

    conn.close()

def validateuseredit(fieldent, option, userid, role, editwin):
    #validates the newly entered email
    entry = fieldent.get()
    option = option.get()
    conn = sqlite3.connect("Homework Database")
    c = conn.cursor()
    if option == "firstname":
        if len(entry)> 20:
            messagebox.showerror("Error", "Firstname too long")
            return
        elif len(entry)< 3:
            messagebox.showerror("Error", "Firstname too short")
            return
    elif option == "surname":
        if len(entry)> 30:
            messagebox.showerror("Error", "Surname too long")
            return
        elif len(entry)< 3:
            messagebox.showerror("Error", "Surname too short")
            return
    elif option == "email":
        
        if role == "Student":
            c.execute("SELECT email FROM Students WHERE email = ?",(entry,))
        elif role == "Teacher":
            c.execute("SELECT email FROM Teachers WHERE email = ?",(entry,))            
        checkuser = c.fetchone()
        #checks if email already exists
        try:
            temp = len(checkuser)
            duplicate = True
        except:
            duplicate = False
        if not checkdomain(email):
            #checks if email domain exists
            messagebox.showerror("Error", "Invalid email")
        elif duplicate == True:
            messagebox.showerror("Error", "email already exists")
            return
        elif len(entry)> 30:
            messagebox.showerror("Error", "Surname too long")
            return
        elif len(entry)< 3:
            messagebox.showerror("Error", "Surname too short")
            return

    elif option == "surname":
        if len(entry)> 30:
            messagebox.showerror("Error", "Password too long")
            return
        elif len(entry)< 3:
            messagebox.showerror("Error", "Password too short")
            return
        elif (specialchars.search(entry) == None) and (numbers.search(entry) == None):
            #if password doesn't contain a number or special character
            messagebox.showerror("Error", "Password must contain one digit and one special character")
            return

    if role == "Student":
        if option == "firstname":    
            c.execute("UPDATE Students SET firstname = ? WHERE studentid = ?",(entry, userid))
            conn.commit()
        elif option == "surname":
            c.execute("UPDATE Students SET surname = ? WHERE studentid = ?",(entry, userid))
            conn.commit()
        elif option == "email":
            c.execute("UPDATE Students SET email = ? WHERE studentid = ?",(entry, userid))
            conn.commit()
        elif option == "password":
            c.execute("UPDATE Students SET password = ? WHERE studentid = ?",(entry, userid))
            conn.commit()
            
    elif role == "Teacher":
        if option == "firstname":
            c.execute("UPDATE Teachers SET firstname = ? WHERE teacherid = ?",(entry, userid))
            conn.commit()
        elif option == "surname":
            c.execute("UPDATE Teachers SET surname = ? WHERE teacherid = ?",(entry, userid))
            conn.commit()
        elif option == "email":
            c.execute("UPDATE Teachers SET email = ? WHERE teacherid = ?",(entry, userid))
            conn.commit()
        elif option == "firstname":
            c.execute("UPDATE Teachers SET password = ? WHERE password = ?",(entry, userid))
            conn.commit()

    editwin.destroy()
    conn.close()
            
def studenthome(studentid):
    #student homescreen of application
    student_home = tk.Tk()
    student_home.title("Home")
    close_home = tk.Button(student_home, text="Close", padx=10, pady=5, command = (student_home.destroy))
    close_home.place(x=600, y=650)
    #making the treeview
    student_home.geometry("1200x625-40-40")
    subtitlelbl = tk.Label(student_home, text = "Homework Tracker", font = ("Ariel", 20, "bold")).pack()
    style = ttk.Style()
    style.theme_use("alt")
    style.configure("Treeview", background = "silver", foreground = "black", rowheight = 35, fieldbackground = "silver")
    style.map("Treeview", background = [("selected","light green")])
    tree = ttk.Treeview(student_home, show = "headings")
    tree["columns"] = ("1","2","3","4")
    
    #making the column headings
    tree.heading("#1", text="Task")
    tree.heading("#2", text="Class")
    tree.heading("#3", text="Description")
    tree.heading("#4", text="Due")

    tree.place(x=10, y=250)

    #making the scroll wheel
    treeScroll = ttk.Scrollbar(student_home)
    treeScroll.configure(command=tree.yview)
    tree.configure(yscrollcommand = treeScroll.set)
    treeScroll.pack(side = RIGHT, fill = BOTH)
    tree.place(x=10, y=260)

    addstudenttaskstotree(tree, studentid)

    #creates and places the tickoff button    
    tickoffbtn = tk.Button(text = "Tick Off Task", command = lambda: tickofftask(tree, studentid))
    tickoffbtn.place(x=10, y=220)

    #creates and places the refresh button
    refreshbtn = tk.Button(text = "Refresh Page", command = lambda: addstudenttaskstotree(tree, studentid))
    refreshbtn.place(x=105, y=220)

    #creates and places the join class button
    joinclassbtn = tk.Button(text = "Join Class", command = lambda: joinclasswindow(studentid))
    joinclassbtn.place(x=200, y=220)

    #creates and places the view task details button
    viewtaskbtn = tk.Button(text = "View Task", command = lambda: viewtask(tree))
    viewtaskbtn.place(x=280, y=220)

    #creates and places the log out button
    logoutbtn = tk.Button(text = "Log Out", command = lambda: studentlogout(student_home))
    logoutbtn.place(x=1000, y=575)

    #creates and places the submit work button
    submitworkbtn = tk.Button(text = "Enter Work", command = lambda: submitwork(studentid, tree))
    submitworkbtn.place(x=360, y=220)

    #creates and places the join chat button
    joinchatbtn = tk.Button(text = "Join Chat", command = lambda: joinchat())
    joinchatbtn.place(x=440, y=220)

    #creates and places the filter dropdown and button
    conn = sqlite3.connect("Homework Database")
    c = conn.cursor()
    c.execute("SELECT c.classname FROM Classes c, studentsinclass s WHERE studentid = ? AND c.classid = s.classid",(studentid,)) 
    classes = c.fetchall()
    classlist = ["All"]
    for x in range (len(classes)):
        classname = ((classes[x])[0])
        classlist.append(classname)

    option = tk.StringVar(student_home)
    option.set(classlist[0])
    classoption = tk.OptionMenu(student_home, option, *classlist)
    classoption.place(x=9, y=180)

    filterclassbtn = tk.Button(student_home, text="Filter", command = lambda: studentfilterclass(option, studentid, tree))
    filterclassbtn.place(x=90, y=183)

def studentfilterclass(option, studentid, tree):
    #filters the homework to display only the tasks from the selected class
    conn = sqlite3.connect("Homework Database")
    c = conn.cursor()
    selectedclass = option.get()
    if selectedclass == "All":
        addstudenttaskstotree(tree, studentid)
    else:
        c.execute("SELECT classid FROM Classes WHERE classname = ?",(selectedclass,))
        classid = c.fetchone()
        classid = classid[0]
        
        tree.delete(*tree.get_children())
             
        c.execute("SELECT h.taskname, c.classname, h.description, h.due FROM Homework h, Classes c WHERE c.classid = ? AND h.classid = c.classid ORDER BY h.due",(classid,))
        for row in c:
            tree.insert("", "end", values=row[0:4])

def submitwork(studentid, tree):
    #opens the window to let the student submit work
    try:
        selected = tree.focus()
        selected_details = tree.item(selected)
        details = selected_details.get("values")
        taskname = details[0]
        conn = sqlite3.connect("Homework Database")
        c = conn.cursor()
        c.execute("SELECT taskid FROM Homework WHERE taskname = ?",(taskname,))
        taskid = c.fetchone()
        taskid = taskid[0]
        c.execute("SELECT work FROM studenthomework WHERE studentid = ? AND taskid = ?",(studentid, taskid))
        work = c.fetchone()
        work = str(work)
        if work != None:
            if work[0] == "(":
                work = work.replace("(","")
                work = work.replace(")","")
                work = work.replace(",","")
                work = work.replace("'","")
           
        c.execute("SELECT submitted FROM studenthomework WHERE studentid = ? AND taskid = ?",(studentid, taskid))
        submitted = c.fetchone()
        if submitted != None:
            submitted = submitted[0]
        if submitted == ("True"):
            messagebox.showerror("Error", "Work has already been submitted for this task")
            return
        
        conn.close()
       
        workwin = tk.Tk()
        workwin.title("Enter Work")
        worktxt = tk.Text(workwin, width = 100, height = 15, font = ("Calibri", 10))
        savebtn = tk.Button(workwin, text = "Save", command = lambda: validateworksave(worktxt, taskid, studentid, workwin))
        submitbtn = tk.Button(workwin, text = "Submit Work", command = lambda: validateworkdata(worktxt, taskid, studentid, workwin))
        if work != None and work != "None":
            worktxt.insert(tk.END, work)            
        worktxt.pack()
        savebtn.pack()
        submitbtn.pack()
        selected = tree.focus()
        workwin.mainloop()

        
    except:
        messagebox.showerror("Error", "No Task Selected")

def validateworksave(worktxt, taskid, studentid, workwin):
    #validates the work the student wishes to save
    work = worktxt.get("1.0","end-1c")
    if len(work) == 0:
        messagebox.showerror("Error", "Work cannot be left blank")
    elif len(work) >= 3000:
        messagebox.showerror("Error", "Work must be less than 3000 characters")
    else:
        workwin.destroy()
        saveworkdata(work, taskid, studentid)

def saveworkdata(work, taskid, studentid):
    #saves the work to the database but does not submit
    conn = sqlite3.connect("Homework Database")
    c = conn.cursor()
    workid = ("1")
    unique = False
    while not unique:
        workid = str(workid)
        c.execute("SELECT workid FROM studenthomework WHERE workid = ?",(workid))
        uniquetest = c.fetchone()
        if uniquetest == None:
            unique = True
        else:
            workid = int(workid) + 1
            unique = False
            
    submitted = ("False")
    c.execute("DELETE FROM studenthomework WHERE studentid = ? AND taskid = ?",(studentid, taskid))
    conn.commit()
    c.execute("INSERT INTO studenthomework(studentid, taskid, work, submitted, workid) VALUES(?,?,?,?, ?)",(studentid, taskid, work, submitted, workid))
    conn.commit()
    conn.close()

def validateworkdata(worktxt, taskid, studentid, workwin):
    #validates the work the student submits
    work = worktxt.get("1.0","end-1c")
    conn = sqlite3.connect("Homework Database")
    c = conn.cursor()
    c.execute("SELECT taskid FROM studenthomework WHERE studentid = ? AND taskid = ?",(studentid, taskid))
    check = c.fetchone()
    c.execute("SELECT submitted FROM studenthomework WHERE studentid = ? AND taskid = ?",(studentid, taskid))
    submitted = c.fetchone()
    if submitted != None:
        submitted = submitted[0]
        
    if len(work) == 0:
        messagebox.showerror("Error", "Work cannot be left blank")
    else:
        workwin.destroy()
        submitworkdata(work, taskid, studentid)
    conn.close()
    
def submitworkdata(work, taskid, studentid):
    #saves the work to the database and submits it
    conn = sqlite3.connect("Homework Database")
    c = conn.cursor()
    workid = ("1")
    unique = False
    while not unique:
        workid = str(workid)
        c.execute("SELECT workid FROM studenthomework WHERE workid = ?",(workid))
        uniquetest = c.fetchone()
        if uniquetest == None:
            unique = True
        else:
            workid = int(workid) + 1
            unique = False
    submitted = ("True")
    c.execute("DELETE FROM studenthomework WHERE studentid = ? AND taskid = ?",(studentid, taskid))
    conn.commit()
    c.execute("INSERT INTO studenthomework(studentid, taskid, work, submitted, workid) VALUES(?,?,?,?,?)",(studentid, taskid, work, submitted, workid))
    conn.commit()
    conn.close()

def studentlogout(student_home):
    #logs out the student account
    student_home.destroy()
    mainmenu()

def viewtask(tree):
    #views expanded info on the selected task
    selected = tree.focus()
    selected_details = tree.item(selected)
    details = selected_details.get("values")
    try:
        viewtask = tk.Tk()
        conn = sqlite3.connect("Homework Database")
        c = conn.cursor()
        taskname = details[0]
        classname = details[1]
        description = details[2]
        due = details[3]
        c.execute("SELECT c.teacherid FROM Classes c, Homework h WHERE h.taskname = ? AND c.classid = h.classid",(taskname,))
        teacherid = c.fetchone()
        teacherid = teacherid[0]
        c.execute("SELECT firstname FROM Teachers WHERE teacherid = ?",(teacherid,))
        firstname = c.fetchone()
        firstnane = firstname[0]
        c.execute("SELECT surname FROM Teachers WHERE teacherid = ?",(teacherid,))
        surname = c.fetchone()
        surname = surname[0]
        surname = surname[0]
    
        viewtask.title(taskname)
    
        temp = str(firstname[0])
        teachername = (surname + " " + temp)
    
        classnamelbl = tk.Label(viewtask, text = ("Class - " + classname), padx = 70).pack()
        teachernamelbl = tk.Label(viewtask, text = ("Set by - " + teachername)).pack()
        duelbl = tk.Label(viewtask, text = ("Due on - " + due)).pack()
        descriptionlbl = tk.Label(viewtask, text = ("Description - " + description)).pack()

        closebtn = tk.Button(viewtask, text = "Close", command = viewtask.destroy).pack()
        conn.close()
    
    except:
        messagebox.showerror("Error", "No Task Selected")
        viewtask.destroy()

def joinclasswindow(studentid):
    #opens the window to let the student enter a code to join a class
    joinclasswin = tk.Tk()
    joinclasswin.title("Join Class")
    codelbl = tk.Label(joinclasswin, text="Enter 5-digit code", padx = 10)
    codeent = tk.Entry(joinclasswin)
    submitbtn = tk.Button(joinclasswin, text = "Submit", command = lambda: verifycode(studentid, codeent, joinclasswin))
    codelbl.pack()
    codeent.pack()
    submitbtn.pack()

def verifycode(studentid, codeent, joinclasswin):
    #verifies that the code is valid and that the student isn't already in the class
    code = codeent.get()
    conn = sqlite3.connect("Homework Database")
    c = conn.cursor()
    c.execute("SELECT code FROM Classes WHERE code = ?",(code,))
    checkcode = c.fetchone()

    if checkcode != None:
        c.execute("SELECT classid FROM Classes WHERE code = ?",(code,))
        classid = c.fetchone()
        classid = classid[0]
        c.execute("SELECT classid FROM studentsinclass WHERE studentid = ? AND classid = ?",(studentid, classid))
        classidcheck = c.fetchall()
    
        if classidcheck != []:
            messagebox.showerror("Error", "Already in class")
            return
        
        else:
            joinclass(studentid, code)
            closewindow(joinclasswin)
    else:
        messagebox.showerror("Error", "Invalid Code")

    conn.close()
        
def joinclass(studentid, code):
    #adds the student to the class
    conn = sqlite3.connect("Homework Database")
    c = conn.cursor()
    c.execute("SELECT classid FROM Classes WHERE code = ?",(code,))
    classid = c.fetchone()
    classid = classid[0]
    c.execute("INSERT INTO studentsinclass(studentid,classid) VALUES(?,?)",(studentid, classid))
    conn.commit()
    conn.close()
    
def addstudenttaskstotree(tree, studentid):
    #deleting the values in the student treeview then repopulating it from the database, also works to refresh
    conn = sqlite3.connect("Homework Database")
    c = conn.cursor()
    tree.delete(*tree.get_children())
    c.execute("SELECT classid FROM studentsinclass WHERE studentid = ?",(studentid,))
    classid = c.fetchall()

    for x in range(len(classid)):
        dataclassid = classid[x]
        dataclassid = dataclassid[0]
        c.execute("SELECT h.taskname, c.classname, h.description, h.due FROM Homework h, Classes c WHERE c.classid = ? AND h.classid = c.classid ORDER BY h.due",(dataclassid,))
        for row in c:
            tree.insert("", "end", values=row[0:4])

    conn.close()

def tickofftask(tree, studentid):
    #removes the selected task from the database then refreshes table to remove from the treeview aswell
    selected = tree.focus()
    selected_details = tree.item(selected)
    details = selected_details.get("values")
    try:
        selected_task = details[0]
        conn = sqlite3.connect("Homework Database")
        c = conn.cursor()
        c.execute("DELETE FROM Homework WHERE taskname = ?",(selected_task,))
        conn.commit()
        addstudenttaskstotree(tree, studentid)
    except:
        messagebox.showerror("Error", "No Task Selected")
        pass

    conn.close()

def teacherhome(login, logemail, teacherid):
    #teacher homescreen of application
    teacher_home = tk.Tk()
    teacher_home.title("Home")
    close_home = tk.Button(teacher_home, text="Close", padx=10, pady=5, command = (teacher_home.destroy))
    close_home.place(x=600, y=650)
    #making the treeview
    teacher_home.geometry("1200x625-40-40")
    subtitlelbl = tk.Label(teacher_home, text = "Homework Tracker", font = ("Ariel", 20, "bold")).pack()
    style = ttk.Style()
    style.theme_use("alt")
    style.configure("Treeview", background = "silver", foreground = "black", rowheight = 35, fieldbackground = "silver")
    style.map("Treeview", background = [("selected","light green")])
    tree = ttk.Treeview(teacher_home, show = "headings")
    tree["columns"] = ("1","2","3","4")
    
    #making the column headings
    tree.heading("#1", text="Task")
    tree.heading("#2", text="Class")
    tree.heading("#3", text="Description")
    tree.heading("#4", text="Due")

    tree.place(x=10, y=250)

    #making the scroll wheel
    treeScroll = ttk.Scrollbar(teacher_home)
    treeScroll.configure(command=tree.yview)
    tree.configure(yscrollcommand = treeScroll.set)
    treeScroll.pack(side = RIGHT, fill = BOTH)
    tree.place(x=10, y=260)

    addteachertaskstotree(tree, teacherid)

    #gets the teacher id to be used in other functions
    conn = sqlite3.connect("Homework Database")
    c = conn.cursor()
    c.execute("SELECT teacherid FROM Teachers WHERE email = ?",(logemail,))
    teacherid = c.fetchone()

    #creates and places the tickoff button    
    deletetaskbtn = tk.Button(text = "Delete Task", command = lambda: deletetask(tree, teacherid))
    deletetaskbtn.place(x=10, y=220)
    
    #creates and places the refresh button
    refreshbtn = tk.Button(text = "Refresh Page", command = lambda: addteachertaskstotree(tree, teacherid))
    refreshbtn.place(x=100, y=220)

    #creates and places the create class button
    createclassbtn = tk.Button(text = "Create New Class", command = lambda: createclass(teacherid))
    createclassbtn.place(x=200, y=220)
    
    #creates and places the create homework button
    date = ()
    createtaskbtn = tk.Button(text = "Create New Task", command = lambda: createtask(teacherid, date))
    createtaskbtn.place(x=320, y=220)

    #creates and places the view task details button
    viewtaskbtn = tk.Button(text = "View Task", command = lambda: viewtask(tree))
    viewtaskbtn.place(x=440, y=220)

    #creates and places the log out button
    logoutbtn = tk.Button(text = "Log Out", command = lambda: teacherlogout(teacher_home))
    logoutbtn.place(x=1000, y=575)

    #creates and places the view submitted work button
    viewworkbtn = tk.Button(text = "View Work", command = lambda: viewwork(tree))
    viewworkbtn.place(x=530, y=220)

    #creates and places the edit class button
    editclassbtn = tk.Button(text = "Edit Class", command = lambda: editclass(teacherid))
    editclassbtn.place(x=620, y=220)

    #creates and places the join chat button
    joinchatbtn = tk.Button(text = "Join Chat", command = lambda: joinchat())
    joinchatbtn.place(x=710, y=220)

    #creates and places the filter dropdown and button
    c.execute("SELECT classname FROM Classes WHERE teacherid = ?",(teacherid))
    classes = c.fetchall()
    classlist = ["All"]
    for x in range (len(classes)):
        classname = ((classes[x])[0])
        classlist.append(classname)

    option = tk.StringVar(teacher_home)
    option.set(classlist[0])
    classoption = tk.OptionMenu(teacher_home, option, *classlist)
    classoption.place(x=9, y=180)

    filterclassbtn = tk.Button(teacher_home, text="Filter", command = lambda: teacherfilterclass(option, teacherid, tree))
    filterclassbtn.place(x=90, y=183)

    conn.close()

def joinchat():
    #runs the client program
    with open("client.py") as file:
        exec(file.read(), globals())

def teacherfilterclass(option, teacherid, tree):
    #filters to show only the tasks from the selected class
    conn = sqlite3.connect("Homework Database")
    c = conn.cursor()
    selectedclass = option.get()
    if selectedclass == "All":
        addteachertaskstotree(tree, teacherid)
    else:
        c.execute("SELECT classid FROM Classes WHERE classname = ?",(selectedclass,))
        classid = c.fetchone()
        classid = classid[0]
        
        tree.delete(*tree.get_children())
             
        c.execute("SELECT h.taskname, c.classname, h.description, h.due FROM Homework h, Classes c WHERE c.classid = ? AND h.classid = c.classid ORDER BY h.due",(classid,))
        for row in c:
            tree.insert("", "end", values=row[0:4])
        
def editclass(teacherid):
    #opens a window to let the teacher choos the class to edit
    conn = sqlite3.connect("Homework Database")
    c = conn.cursor()
    c.execute("SELECT classname FROM Classes WHERE teacherid = ?",(teacherid))
    classes = c.fetchall()
    classlist = []
    for x in range (len(classes)):
        classname = ((classes[x])[0])
        classlist.append(classname)

    editwin = tk.Tk()
    editwin.title("Edit Class")
    classnamelbl = tk.Label(editwin, text="Select Class")
    option = tk.StringVar(editwin)
    option.set(classlist[0])
    classoption = tk.OptionMenu(editwin, option, *classlist)
    classnamelbl.pack()
    classoption.pack()
    select = tk.Button(editwin, text="Select", command = lambda: createclassobject(option, editwin))
    select.pack()
    conn.close()

def createclassobject(option, editwin):
    #create a new object of the Class class with the attributes from the database
    classname = option.get()
    editwin.destroy()
    conn = sqlite3.connect("Homework Database")
    c = conn.cursor()
    c.execute("SELECT classname, subject, code, classid FROM Classes WHERE classname = ?",(classname,))
    classdata = c.fetchall()
    conn.close()
    classdata = classdata[0]
    classname = classdata[0]
    classsubject = classdata[1]
    classcode = classdata[2]
    classid = classdata[3]
    classtoedit = Class(classname, classsubject, classcode, classid)
    classtoedit.editscreen(classtoedit.classid)
    conn.close()
    
class Class():

    def __init__(self, classname, subject, code, classid):
        #class constructor
        self.classname = classname
        self.subject = subject
        self.code = code
        self.classid = classid

    def editscreen(self, classid):
        #opens the window to edit the class
        conn = sqlite3.connect("Homework Database")
        c = conn.cursor()
        
        editwin = tk.Tk()
        editwin.title("Edit Class")
        #making the treeview
        editwin.geometry("330x400")
        namelbl = tk.Label(editwin, text = (self.classname), font = ("Ariel", 20, "bold")).pack()
        codelbl = tk.Label(editwin, text = ("Code:", self.code)).pack()
        style = ttk.Style()
        style.theme_use("alt")
        style.configure("Treeview", background = "silver", foreground = "black", rowheight = 35, fieldbackground = "silver")
        style.map("Treeview", background = [("selected","light green")])
        edittree = ttk.Treeview(editwin, show = "headings")
        edittree["columns"] = ("1","2","3")
    
        #making the column headings
        edittree.heading("#1", text="Firstname")
        edittree.column("#1", width = 100)
        edittree.heading("#2", text="Surname")
        edittree.column("#2", width = 100)
        edittree.heading("#3", text="ID")
        edittree.column("#3", width = 40)

        #making the scroll wheel
        treeScroll = ttk.Scrollbar(editwin)
        treeScroll.configure(command=edittree.yview)
        edittree.configure(yscrollcommand = treeScroll.set)
        treeScroll.pack(side = RIGHT, fill = BOTH)
        edittree.place(x=10, y=260)
        
        c.execute("SELECT s.firstname, s.surname, s.studentid FROM Students s, studentsinclass c WHERE classid = ? AND s.studentid = c.studentid",(classid,))
        for row in c:
            edittree.insert("", "end", values=row[0:3])

        #creates and places the change class name button
        changename = tk.Button(editwin, text = "Change Class Name", command = lambda: Class.changeclassname(self, editwin))
        changename.place(x=20, y=80)

        #creates and places the remove student button
        remove = tk.Button(editwin, text = "Remove Student", command = lambda: Class.removestudent(self, edittree, classid))
        remove.place(x=150, y=80)
                
        edittree.place(x=40, y=120)
        
        editwin.mainloop()
        conn.close()

    def removestudent(self, edittree, classid):
        #removes the selected student from the class then refreshes the treeview
        try:
            selected = edittree.focus()
            selected_details = edittree.item(selected)
            details = selected_details.get("values")
            studentid = details[2]
            conn = sqlite3.connect("Homework Database")
            c = conn.cursor()
            c.execute("DELETE FROM studentsinclass WHERE studentid = ? AND classid = ?",(studentid, classid))
            conn.commit()

            edittree.delete(*edittree.get_children())
            c.execute("SELECT s.firstname, s.surname, s.studentid FROM Students s, studentsinclass c WHERE classid = ? AND s.studentid = c.studentid",(classid,))
            for row in c:
                edittree.insert("", "end", values=row[0:3])
            
            conn.close()

        except:
            messagebox.showerror("Error", "You must select a student to remove")

    def changeclassname(self, editwin):
        #lets the user type a new name for the class
        change = tk.Tk()
        changelbl = tk.Label(change, text = "Enter new name", padx=10)
        nameent = tk.Entry(change)
        submitbtn = tk.Button(change, text = "Submit", command = lambda: Class.validatechange(self, nameent, change, editwin))
        changelbl.pack()
        nameent.pack()
        submitbtn.pack()
        change.mainloop()

    def validatechange(self, nameent, change, editwin):
        #checks that the newly entered name is valid
        name = nameent.get()
        conn = sqlite3.connect("Homework Database")
        c = conn.cursor()
        c.execute("SELECT classname FROM Classes WHERE classname = ?",(name,))
        checkname = c.fetchone()
    
        #checks if classname already exists
        try:
            temp = len(checkname)
            duplicate = True
        except:
            duplicate = False

        if duplicate == True:
            messagebox.showerror("Error", "Class name already exists")
        elif len(name)<1:
            messagebox.showerror("Error", "Class name cannot be left blank")
        elif len(name)>20:
            messagebox.showerror("Error", "Class name cannot be longer than 20 characters")
        else:
            c.execute("UPDATE Classes SET classname = ? WHERE classname = ?",(name, self.classname))
            conn.commit()
            self.classname = name
            conn.close()
            change.destroy()
            editwin.destroy()
            Class.editscreen(self, self.classid)

def addteachertaskstotree(tree, teacherid):
    #deleting the values in the teacher treeview then repopulating it from the database, also works to refresh
    conn = sqlite3.connect("Homework Database")
    c = conn.cursor()
    tree.delete(*tree.get_children())
    try:
        teacherid = teacherid[0]
    except:
        pass
    c.execute("SELECT classid FROM Classes WHERE teacherid = ?",(teacherid,))
    classid = c.fetchall()

    for x in range(len(classid)):
        dataclassid = classid[x]
        dataclassid = dataclassid[0]
        c.execute("SELECT h.taskname, c.classname, h.description, h.due FROM Homework h, Classes c WHERE c.classid = ? AND h.classid = c.classid ORDER BY h.due",(dataclassid,))
        for row in c:
            tree.insert("", "end", values=row[0:4])
    conn.close()

def viewwork(tree):
    #making and populating the view work tree
    try:
        viewwork = tk.Tk()
        viewwork.title("View Work")
        close = tk.Button(viewwork, text="Close", padx=10, pady=5, command = (viewwork.destroy))
        #making the treeview
        viewwork.geometry("420x200")
        style = ttk.Style()
        style.theme_use("alt")
        style.configure("Treeview", background = "silver", foreground = "black", rowheight = 35, fieldbackground = "silver")
        style.map("Treeview", background = [("selected","light green")])
        worktree = ttk.Treeview(viewwork, show = "headings")
        worktree["columns"] = ("1","2","3")
    
        #making the column headings
        worktree.heading("#1", text="Firstname")
        worktree.column("#1", width = 100)
        worktree.heading("#2", text="Surname")
        worktree.column("#2", width = 100)
        worktree.heading("#3", text="Work")

        worktree.place(x=0, y=0)
        close.pack

        #making the scroll wheel
        treeScroll = ttk.Scrollbar(viewwork)
        treeScroll.configure(command=worktree.yview)
        worktree.configure(yscrollcommand = treeScroll.set)
        treeScroll.pack(side = RIGHT, fill = BOTH)
        worktree.pack

        #populating the tree
        selected = tree.focus()
        selected_details = tree.item(selected)
        details = selected_details.get("values")
        taskname = details[0]
        conn = sqlite3.connect("Homework Database")
        c = conn.cursor()
        c.execute("SELECT taskid FROM Homework WHERE taskname = ?",(taskname,))
        taskid = c.fetchall()
        taskid = taskid[0]
        taskid = taskid[0]
        c.execute("SELECT workid FROM studenthomework WHERE taskid = ?",(taskid,))
        workid = c.fetchall()
    
        for x in range(len(workid)):
            tempid = workid[x]
            tempid = tempid[0]
            submitcheck = "True"
            c.execute("SELECT s.firstname, s.surname, h.work FROM studenthomework h, Students s WHERE taskid = ? AND submitted = ? AND h.studentid = s.studentid",(tempid, submitcheck))
            for row in c:
                worktree.insert("", "end", values=row[0:3])

        conn.close()

    
    except:
        messagebox.showerror("Error", "No task selected")
        viewwork.destroy()

def teacherlogout(teacher_home):
    #logs out the teachers account
    teacher_home.destroy()
    mainmenu()

def createtask(teacherid, date):
    #gets the list of classes the teacher is in
    conn = sqlite3.connect("Homework Database")
    c = conn.cursor()
    c.execute("SELECT classname FROM Classes WHERE teacherid = ?",(teacherid))
    classes = c.fetchall()
    classlist = []
    for x in range (len(classes)):
        classname = ((classes[x])[0])
        classlist.append(classname)
    
    #window to enter information and create a new homework task
    createtask = tk.Tk()
    createtask.title("Create New Task")
    tasknamelbl = tk.Label(createtask, text="Task Name", padx=90)
    tasknameent = tk.Entry(createtask)
    taskdesclbl = tk.Label(createtask, text="Task Description")
    taskdesctxt = tk.Text(createtask, height = 5, width = 20)
    classnamelbl = tk.Label(createtask, text="Select Class")
    option = tk.StringVar(createtask)
    option.set(classlist[0])
    classoption = tk.OptionMenu(createtask, option, *classlist)
    datelbl = tk.Label(createtask, text = "Select Due Date")
    datebtn = tk.Button(createtask, text = "Change Date", command = lambda: calendar(date, datelbl, createtask))
    createbtn = tk.Button(createtask, text = "Create Task", command = lambda: validatetaskdata(tasknameent, taskdesctxt, option, datelbl, teacherid, createtask))
    
    tasknamelbl.pack()
    tasknameent.pack()
    taskdesclbl.pack()
    taskdesctxt.pack()
    classnamelbl.pack()
    classoption.pack()
    datelbl.pack()
    datebtn.pack()
    createbtn.pack()

    createtask.mainloop()
    conn.close()

def validatetaskdata(tasknameent, taskdesctxt, option, datelbl, teacherid, createtask):
    #validates the entered data from the create task window
    date = datelbl.cget("text")
    taskname = tasknameent.get()
    taskdesc = taskdesctxt.get("1.0","end-1c")
    conn = sqlite3.connect("Homework Database")
    c = conn.cursor()
    c.execute("SELECT taskname FROM Homework WHERE taskname = ?",(taskname,))
    checkname = c.fetchone()
    #checks if taskname already exists
    try:
        temp = len(checkname)
        duplicate = True
    except:
        duplicate = False

    if duplicate == True:
        messagebox.showerror("Error", "Task name already exists")
    elif date == ("Select Due Date"):
        messagebox.showerror("Error", "You need to select a due date")
    elif len(taskname) < 1:
        messagebox.showerror("Error", "Task name cannot be left blank")
    elif len(taskname) > 50:
        messagebox.showerror("Error", "Task name cannot be longer than 50 characters")
    elif len(taskdesc) < 1:
        messagebox.showerror("Error", "Description cannot be left blank")
    elif len(taskdesc) > 200:
        messagebox.showerror("Error", "Description cannot be longer than 200 characters")
    else:
        addtaskdata(tasknameent, taskdesctxt, option, datelbl, teacherid, createtask)

    conn.close()

def addtaskdata(tasknameent, taskdesctxt, option, datelbl, teacherid, createtask):
    #adds the task data to the database
    conn = sqlite3.connect("Homework Database")
    c = conn.cursor()
    taskname = tasknameent.get()
    taskdesc = taskdesctxt.get("1.0","end-1c")
    taskclass = option.get()
    date = datelbl.cget("text")
    date = date.replace("Selected Due Date is: ", "")

    taskid = ("1")
    unique = False
    while not unique:
        taskid = str(taskid)
        c.execute("SELECT taskid FROM Homework WHERE taskid = ?",(taskid))
        uniquetest = c.fetchone()
        if uniquetest == None:
            unique = True
        else:
            taskid = int(taskid) + 1
            unique = False
            
    teacherid = teacherid[0]
    
    c.execute("SELECT classid FROM Classes WHERE classname = ?",(taskclass,))
    classid = c.fetchone()
    classid = classid[0]

    c.execute("INSERT INTO Homework(taskname, teacherid, classid, description, due, taskid) VALUES(?,?,?,?,?,?)",(taskname, teacherid, classid, taskdesc, date, taskid))
    conn.commit()

    closewindow(createtask)
    conn.close()

def calendar(date, datelbl, createtask):
    #opens the calendar and returns the selected date
    win = tk.Tk()
    win.title("Due Date")
    cal = Calendar(win)
    cal.pack()

    def getdate():
        #gets the selected date from the calendar
        date = cal.get_date()
        datelbl.config(text = "Selected Due Date is: " + cal.get_date())
        closewindow(win)
        
    button = tk.Button(win, text = "Select Due Date", command = getdate)
    button.pack()

    win.mainloop()

def createclass(teacherid):
    #makes the create class window
    createclass = tk.Tk()
    createclass.title("Create Class")
    namelbl = tk.Label(createclass, text = "Class Name", padx = 10)
    nameent = tk.Entry(createclass)
    subjects = ("Mathematics", "English", "Physics", "Chemistry", "Biology", "History", "Geography", "Computer Science", "Psychology")
    option = tk.StringVar(createclass)
    option.set("Mathematics")
    subjectoption = tk.OptionMenu(createclass, option, *subjects)
    createbtn = tk.Button(createclass, text = "Create", command = lambda: validateclassdata(nameent, option, teacherid, createclass))
    cancelbtn = tk.Button(createclass, text = "Cancel", command = createclass.destroy)
    namelbl.pack()
    nameent.pack()
    subjectoption.pack()
    createbtn.pack()
    cancelbtn.pack()

def validateclassdata(nameent, option, teacherid, createclass):
    #validates the entered name for the class
    name = nameent.get()
    conn = sqlite3.connect("Homework Database")
    c = conn.cursor()
    c.execute("SELECT classname FROM Classes WHERE classname = ?",(name,))
    checkname = c.fetchone()
    
    #checks if classname already exists
    try:
        temp = len(checkname)
        duplicate = True
    except:
        duplicate = False

    if duplicate == True:
        error = tk.Tk()
        error.title("Error")
        errorlbl = tk.Label(error, text = "Class name already exists", fg="red")
        errorbtn = tk.Button(error, text = "Accept", command = lambda: closewindow(error))
        errorlbl.pack()
        errorbtn.pack()
    elif len(name)<1:
        error = tk.Tk()
        error.title("Error")
        errorlbl = tk.Label(error, text = "Class name cannot be left blank", fg="red")
        errorbtn = tk.Button(error, text = "Accept", command = lambda: closewindow(error))
        errorlbl.pack()
        errorbtn.pack()
    elif len(name)>20:
        error = tk.Tk()
        error.title("Error")
        errorlbl = tk.Label(error, text = "Class name cannot be longer than 20 characters", fg="red")
        errorbtn = tk.Button(error, text = "Accept", command = lambda: closewindow(error))
        errorlbl.pack()
        errorbtn.pack()
    else:
        addclassdata(name, option, teacherid, createclass)
    conn.close()

def addclassdata(name, option, teacherid, createclass):
    #generates the unique code and adds data to database
    closewindow(createclass)
    subject = str(option.get())
    teacherid = teacherid[0]
    nums = []
    code = ("")
    unique1 = False
    while not unique1:
        for i in range(5):
            num = random.randint(0,9)
            num = str(num)
            code = code + num
        conn = sqlite3.connect("Homework Database")
        c = conn.cursor()
        c.execute("SELECT code FROM Classes WHERE code = ?",(code,))
        uniquetest = c.fetchone()
        if uniquetest == None:
            unique1 = True
        else:
            unique1 = False

    #creates unique classid
    unique2 = False
    classid = ("1")
    while not unique2:
        classid = str(classid)
        c.execute("SELECT classid FROM Classes WHERE classid = ?",(classid,))
        uniquetest = c.fetchone()
        if uniquetest == None:
            unique2 = True
        else:
            classid = int(classid) + 1
            unique2 = False
    c.execute("INSERT INTO Classes(classname, subject, teacherid, code) VALUES(?,?,?,?)",(name, subject, teacherid, code))
    conn.commit()
    conn.close()

def deletetask(tree, teacherid):
    #removes the selected task from the database then refreshes table to remove from the treeview aswell
    #try:
    if True:
        selected = tree.focus()
        selected_details = tree.item(selected)
        details = selected_details.get("values")
        selected_task = details[0]
        conn = sqlite3.connect("Homework Database")
        c = conn.cursor()
        c.execute("SELECT taskid FROM Homework WHERE taskname = ?",(selected_task,))
        taskid = c.fetchone()
        taskid = taskid[0]
        c.execute("DELETE FROM studenthomework WHERE taskid = ?",(taskid,))
        conn.commit()
        c.execute("DELETE FROM Homework WHERE taskname = ?",(selected_task,))
        conn.commit()
        addteachertaskstotree(tree, teacherid)
        conn.close()
    #except:
    else:
        messagebox.showerror("Error", "No task selected")

def main():
    #calls the main menu function
    mainmenu()

if __name__ == "__main__":
    main()
