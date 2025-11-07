import mysql.connector
from flask import session


class AdminOperation:
    def connection(self):
        con = mysql.connector.connect(host='localhost',port=3306,user='root',password='root',database='b12_app')
        return con
    
    def adminLogin(self,user,password):
        if user=='admin' and password=='admin1234':
            session['admin']='admin'
            return True
        
        return False
        
    
    def quizInsert(self,level,ques,opt1,opt2,answer):
        db = self.connection()
        cur = db.cursor()
        sq = "insert into quiz (level,ques,opt1,opt2,answer) values(%s,%s,%s,%s,%s)"
        record = [level,ques,opt1,opt2,answer]
        cur.execute(sq,record)
        db.commit()  #save the database
        cur.close()
        db.close()
        return
    
    def userRecord(self):
        db = self.connection()
        cur = db.cursor()
        sq = "select firstName,lastName,mobile,email from user"
        cur.execute(sq)
        row = cur.fetchall()
        return row

    
    
    
