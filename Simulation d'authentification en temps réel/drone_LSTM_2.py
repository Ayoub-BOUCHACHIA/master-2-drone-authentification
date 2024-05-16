from colorit import *
from models.ModelLSTM import Authenticat_LSTM
import keyboard
import time
from sys import exit
import socket
import os


init_colorit()

#load mission
with open("./exemples_séquence_comportement/fake/data_behavior_2.csv","r") as mission:
    data = mission.readlines()

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.bind((socket.gethostname(), 1234))

s.listen(5)

os.system("")


while True:
    
    # now our endpoint knows about the OTHER endpoint.
    clientsocket, address = s.accept()
    print(f"Connection from {address} has been established.")

    clientsocket.send(bytes(";".join(data[3:15]),'utf-8'))

    #recive adaptative matrix
    print("\n\n\n-----------------------------------------------------------------------------------")
    sequence = clientsocket.recv(4096).decode("utf-8")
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


    for trace in data[15:]:

        print("\n\n\n")
        print(color("sinding trace : "+trace,Colors.red))
        clientsocket.send(bytes(trace,'utf-8'))


        print("\n\n\n-----------------------------------------------------------------------------------")
        msg = clientsocket.recv(512).decode("utf-8")
        print(color("reciving trace : "+msg, Colors.green))
        result = authenticat_lstm.authenticate(new_trace=msg)
        if result[0]>0.5:
            print(color("authentication validated with probability  "+str(result[0]), Colors.green))    
        else:
            print(color("authentication refused with with probability  "+str(result[0]), Colors.red))
            exit()
        print("-----------------------------------------------------------------------------------")

        time.sleep(1)

    print(color("comminication Terminate", Colors.green))   