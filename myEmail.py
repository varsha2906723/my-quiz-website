from flask_mail import *    #pip install flask-mail
class Email:
    def __init__(self,app):
        #...........mail configuration...............
        app.config["MAIL_SERVER"]= 'smtp.gmail.com'
        app.config["MAIL_PORT"]= '587'
        app.config["MAIL_USERNAME"]= 'varshadubey9234@gmail.com'
        app.config["MAIL_PASSWORD"]= 'pfhh ktpc oeff hkim'
        app.config["MAIL_USE_TLS"]= True
        app.config["MAIL_USE_SSL"]= False
        self.mail = Mail(app)    #mail object
        #...................................................
    def compose_mail(self,subject,email,message):
        msg = Message(subject, sender ='varshadubey9234@gmail.com' , recipients = [email])
        msg.body = message
        self.mail.send(msg)
        