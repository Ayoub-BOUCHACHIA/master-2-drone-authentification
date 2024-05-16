
from colorit import *
from models.ModelAdapt import Authenticat_AdaptaMat
import time
import keyboard
from sys import exit
import numpy as np
import socket
import time

#Initialisation parameters
init_colorit()


#load mission
with open("./exemples_séquence_comportement/fake/data_behavior_2.csv","r") as mission:
    data = mission.readlines()


#wait connection
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.connect((socket.gethostname(), 1234))


os.system("")
#send adaptative matrix
s.send(bytes(";".join(data[3:27]),'utf-8'))

#recive adaptative matrix
print("\n\n\n-----------------------------------------------------------------------------------")
adaptaMat = s.recv(4096).decode("utf-8")

print(color("reciving adapta mat : "+adaptaMat, Colors.green), end=" ")
authenticat_AdaptaMat = Authenticat_AdaptaMat(adaptaMat)
#trace authentication
result = authenticat_AdaptaMat.authenticate()

if result[0]>0.5:
    print(color("authentication validated with probability  "+str(result[0]), Colors.green))    
else:
    print(color("authentication refused with with probability  "+str(result[0]), Colors.red))
    exit()
print("-----------------------------------------------------------------------------------")
time.sleep(2)



#communicat
i=27
while i < len(data)-1:

    print("\n\n\n")
    print(color("sinding trace : "+data[i],Colors.red))
    s.send(bytes(data[i],'utf-8'))
    print("\n\n-----------------------------------------------------------------------------------")
    msg = s.recv(512).decode("utf-8")
    print(color("reciving trace : "+msg, Colors.green))
    #trace authentication
    start = time.time()
    result = authenticat_AdaptaMat.authenticate(new_trace=msg)
    end = time.time()
    if result[0]>0.5:
        print(color("authentication validated with probability  "+str(result[0])+"\n (execution time : "+str(end-start)+" ms)", Colors.green))    
    else:
        print(color("authentication refused with with probability  "+str(result[0])+"\n (execution time : "+str(end-start)+" ms)", Colors.red))
        exit()
    print("-----------------------------------------------------------------------------------")
    i+=1
    time.sleep(1)    

print(color("comminication Terminate", Colors.green))    