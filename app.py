from flask import Flask,render_template,request,redirect,url_for,flash,session
from user import UserOperation
from admin import AdminOperation
from encryption import encrypt
from validation import Validation
from myEmail import Email
import random

app = Flask(__name__)
app.secret_key='uyyfyut7655uyfr545r5e5879yygf'

emailObj = Email(app)  # Email Object created
userObj = UserOperation()   # create object of UserOperation (user module)
validObj = Validation()   #create object of Validation class(validation module)
adminObj = AdminOperation()

otp={}   #empty dictionary for otp

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/contact')
def contact():
    return "contact us!!!"

# @app.route('/greeting/<name>')
# def greeting(name):
#     return f"Good Morning {name}"

@app.route('/userSignup',methods=['GET','POST'])
def userSignup():
    if request.method=='GET':
        return render_template('userSignup.html')
    else:
        firstName = request.form['firstName']
        lastName = request.form['lastName']
        email = request.form['email']
        mobile = request.form['mobile']
        password = request.form['password']

        #------ empty validation------------
        fieldList = [firstName,lastName,email,mobile,password]
        status = validObj.checkEmpty(fieldList)
        if status:
            flash("field can't be empty!!!")
            return redirect(url_for('userSignup'))
        #----- mobile validation------------
        status = validObj.checkMobile(mobile)
        if status:
            flash("mobile must be 10 digits")
            return redirect(url_for('userSignup'))
        #----- encrypt password-------------
        password = encrypt(password)
        
        #------- email OTP------------------
        try:
            userObj.userInsert(firstName,lastName,email,mobile,password)
            otp['userOTP'] = random.randint(1000,9999)
            subject ="Dzinex Quiz App: Email Verification"
            message = f"Hello {firstName}\nThis is email verification mail.\nYour OTP is: {otp['userOTP']} \nThank You\nDzinex Quiz App"
            emailObj.compose_mail(subject,email,message)
            return redirect(url_for('emailVerify',userEmail=email))
        except Exception as e:
            flash(f"Something went wrong with email:{e}")
            return redirect(url_for('userSignup'))
        
        
        
    
@app.route('/emailVerify',methods=['GET','POST'])
def emailVerify():
    if request.method == 'GET':
        email = request.args.get('userEmail')
        return render_template('emailVerify.html',userEmail=email)
    else:
        otpInput = int(request.form['otp'])
        userEmail = request.args.get('userEmail')
        if otpInput == otp['userOTP']:
            otp.pop('userOTP',None)  #clear OTP after verification
            flash("Successfully Registered.. Login Now..")
            return redirect(url_for('userLogin'))
        else:
            userObj.userDelete(userEmail)  # user account deleted 
            flash("Your email verification is failed. Try Again..")
            return redirect(url_for('userSignup'))

@app.route('/userLogin',methods=['GET','POST'])
def userLogin():
    if request.method=='GET':
        return render_template('userLogin.html')
    else:
        email = request.form['email']
        password = request.form['password']
        #------ empty validation------------
        fieldList = [email,password]
        status = validObj.checkEmpty(fieldList)
        if status:
            flash("field can't be empty!!!")
            return redirect(url_for('userLogin'))
        #----- encrypt password-------------
        password = encrypt(password)
        #-------check user login--------------
        status = userObj.userLogin(email,password)
        if status:
            return redirect(url_for('userDash'))
        else:
            flash("invalid email or password!!!")
            return redirect(url_for('userLogin'))

@app.route('/userLogout')
def userLogout():
    session.clear()
    flash("logged out successfully!!!")
    return redirect(url_for('userLogin'))

@app.route('/userDash',methods=['GET','POST'])
def userDash():
    if 'userEmail' in session:
        if request.method=='GET':
            return render_template('userDash.html')
        
    else:
        flash("Please login to access this page!!")
        return redirect(url_for('userLogin'))

@app.route('/userProfile',methods=['GET','POST'])
def userProfile():
    if 'userEmail' in session:
        if request.method=='GET':
            data = userObj.userProfile()
            return render_template('userProfile.html',record=data)
        else:
            firstName = request.form['firstName']
            lastName = request.form['lastName']
            mobile = request.form['mobile']
            
            #------ empty validation------------
            fieldList = [firstName,lastName,mobile]
            status = validObj.checkEmpty(fieldList)
            if status:
                flash("field can't be empty!!!")
                return redirect(url_for('userProfile'))
            #----- mobile validation------------
            status = validObj.checkMobile(mobile)
            if status:
                flash("mobile must be 10 digits")
                return redirect(url_for('userProfile'))
            
            userObj.userUpdate(firstName,lastName,mobile)
            flash("your profile is updated successfully!!!")
            return redirect(url_for('userProfile'))
    else:
        flash("Please login to access this page!!")
        return redirect(url_for('userLogin'))

@app.route('/userDelete',methods=['GET','POST'])
def userDelete():
    if 'userEmail' in session:
        if request.method=='GET':
            userObj.userDelete(session['userEmail'])
            flash("your account is deleted successfully..hope see you soon!!")
            return redirect(url_for('userSignup'))
        
    else:
        flash("Please login to access this page!!")
        return redirect(url_for('userLogin'))

@app.route('/userPassword',methods=['GET','POST'])
def userPassword():
    if 'userEmail' in session:
        if request.method=='GET':
            return render_template('userPassword.html')
        else:
            oldPassword = request.form['oldPassword']
            newPassword = request.form['newPassword']
            oldPassword = encrypt(oldPassword)
            newPassword = encrypt(newPassword)
            status=userObj.userPassword(oldPassword,newPassword)
            if status:
                session.clear()
                flash('your password is updated successfully!! Login Again..')
                return redirect(url_for('userLogin'))
            else:
                flash("your old password is invalid!!")
                return redirect(url_for('userPassword'))       
    else:
        flash("Please login to access this page!!")
        return redirect(url_for('userLogin'))

@app.route('/userPlayQuiz',methods=['GET','POST'])
def userPlayQuiz():
    if 'userEmail' in session:
        if request.method=='GET':
            return render_template('userPlayQuiz.html')
        else:
            level = request.form['level']
            quiz = userObj.userQuizQues(level)
            return render_template('userPlayQuiz.html',record=quiz,level=level)
    else:
        flash("Please login to access this page!!")
        return redirect(url_for('userLogin'))

@app.route('/userAnsCheck',methods=['GET','POST'])
def userAnsCheck():
    if 'userEmail' in session:
        if request.method=='POST':
            level = request.args.get('level')
            ans = request.form    #dictionary
            score = userObj.userAnsCheck(ans)
            userObj.scorecardInsert(level,score)
            return redirect(url_for('userScoreBoard',level=level))
    else:
        flash("Please login to access this page!!")
        return redirect(url_for('userLogin'))

@app.route('/userScoreBoard',methods=['GET','POST'])
def userScoreBoard():
    if 'userEmail' in session:
        if request.method=='GET':
            level = request.args.get('level')
            score = userObj.userScore(level)
            topRank = userObj.userTopRank(level)
            total = userObj.userTotal(level)
            return render_template('userScoreBoard.html',score=score,topRank=topRank,level=level,total=total) 
    else:
        flash("Please login to access this page!!")
        return redirect(url_for('userLogin'))

#-----------------------------------------------------------------
#---------------- Admin ------------------------------------------
#-----------------------------------------------------------------

@app.route('/adminLogin',methods=["POST","GET"])
def adminLogin():
    if request.method == 'GET':
        return render_template('adminLogin.html')
    else:
        user = request.form['user']
        password = request.form['password']
        status=adminObj.adminLogin(user,password)
        if status:
            return redirect(url_for('adminDash'))
        else:
            flash("invalid user or password!!!")
            return redirect(url_for('adminLogin'))

@app.route('/adminLogout')
def adminLogout():
    session.clear()
    flash("logged out successfully!!!")
    return redirect(url_for('adminLogin'))

@app.route('/adminDash',methods=['GET','POST'])
def adminDash():
    if 'admin' in session:
        if request.method=='GET':
            return render_template('adminDash.html')
    else:
        flash("Please login to access this page!!")
        return redirect(url_for('adminLogin'))

@app.route('/quizForm',methods=['POST','GET'])
def quizForm():
    if 'admin' in session:
        if request.method == 'GET':
            return render_template('quizForm.html')
        else:
            level = request.form['level']
            ques = request.form['ques']
            opt1 = request.form['opt1']
            opt2 = request.form['opt2']
            answer = request.form['answer']

            adminObj.quizInsert(level,ques,opt1,opt2,answer)
            flash("Question is Added Successfully!!")
            return redirect(url_for('quizForm'))
    else:
        flash("Please login to access this page!!")
        return redirect(url_for('adminLogin'))
    
@app.route('/userRecord',methods=['GET','POST'])
def userRecord():
    if 'admin' in session:
        if request.method=='GET':
            record = adminObj.userRecord()
            return render_template('userRecord.html',record=record)
    else:
        flash("Please login to access this page!!")
        return redirect(url_for('adminLogin'))

if __name__=='__main__':
    app.run(port=5001,debug=True)   # server activate