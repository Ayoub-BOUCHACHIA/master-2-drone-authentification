
from colorit import *
from models.ModelLSTM import Authenticat_LSTM
import time
import keyboard
from sys import exit
import numpy as np
import socket

#Initialisation parameters
init_colorit()


#load mission
with open("./exemples_séquence_comportement/fake/data_behavior_2.csv","r") as mission:
    data = mission.readlines()


#wait connection
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.connect((socket.gethostname(), 1234))


s.send(bytes(";".join(data[3:15]),'utf-8'))

#recive adaptative matrix
print("\n\n\n-----------------------------------------------------------------------------------")
sequence = s.recv(4096).decode("utf-8")
print(color("reciving sequence of trace : "+sequence, Colors.green), end=" ")
authenticat_lstm = Authenticat_LSTM(sequence)
print("\n\n\n-----------------------------------------------------------------------------------")
result = authenticat_lstm.authenticate()
if result[0]>0.5:
    print(color("authentication validated with probability  "+str(result[0]), Colors.green))    
else:
    print(color("authentication refused with with probability  "+str(result[0]), Colors.red))
    exit()
print("-----------------------------------------------------------------------------------")

time.sleep(2)

#communicat
i=15
while i < len(data)-1:

    print("\n\n\n")
    print(color("sinding trace : "+data[i],Colors.red))
    s.send(bytes(data[i],'utf-8'))

    print("\n\n\n-----------------------------------------------------------------------------------")
    msg = s.recv(512).decode("utf-8")
    print(color("reciving trace : "+msg, Colors.green))
    #trace authentication
    result = authenticat_lstm.authenticate(new_trace=msg)
    if result[0]>0.5:
        print(color("authentication validated with probability  "+str(result[0]), Colors.green))    
    else:
        print(color("authentication refused with with probability  "+str(result[0]), Colors.red))
        exit()
    print("-----------------------------------------------------------------------------------")

    i+=1
    time.sleep(1)    


print(color("comminication Terminate", Colors.green))   