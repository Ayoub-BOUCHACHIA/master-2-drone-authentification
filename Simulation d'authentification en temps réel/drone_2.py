from colorit import *
from models.ModelAdapt import Authenticat_AdaptaMat
import keyboard
import time
from sys import exit
import socket
import os
import time

init_colorit()

#load mission
with open("./exemples_séquence_comportement/real/data_behavior_3.csv","r") as mission:
    data = mission.readlines()

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.bind((socket.gethostname(), 1234))

s.listen(5)

os.system("")


while True:
    
    # now our endpoint knows about the OTHER endpoint.
    clientsocket, address = s.accept()
    print(f"Connection from {address} has been established.")

    clientsocket.send(bytes(";".join(data[3:27]),'utf-8'))

    #recive adaptative matrix
    print("\n\n\n-----------------------------------------------------------------------------------")
    adaptaMat = clientsocket.recv(4096).decode("utf-8")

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
    cpt = 27
    for trace in data[27:]:

        print("\n\n\n")
        print(color("sinding trace : "+trace,Colors.red))
        clientsocket.send(bytes(trace,'utf-8'))


        print("\n\n-----------------------------------------------------------------------------------")
        msg = clientsocket.recv(512).decode("utf-8")
        print(color("reciving trace : "+msg, Colors.green))
        start = time.time()
        result = authenticat_AdaptaMat.authenticate(new_trace=msg)
        end = time.time()
        if result[0]>0.5:
            print(color("authentication validated with probability  "+str(result[0])+"\n (execution time : "+str(end-start)+" ms)", Colors.green))    
        else:
            print(color("authentication refused with with probability  "+str(result[0])+"\n (execution time : "+str(end-start)+" ms)", Colors.red))
            exit()
        cpt+=1
        print("-----------------------------------------------------------------------------------")

        time.sleep(1)

    print(color("comminication Terminate", Colors.green))    