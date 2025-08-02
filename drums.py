import numpy as np
import time
import cv2
from pygame import mixer
import matplotlib.pyplot as plt
import sys
import threading
sys.path.insert(0,'C:\\Users\\aritagamer\\Documents\\python_modules')

import try_python
import filtros

mixer.init()
drum_hat = mixer.Sound('./sounds/hit hat pedal.mp3')
drum_hat.set_volume(2.0)
drum_snare = mixer.Sound('./sounds/snare_1.wav')
drum_snare.set_volume(2.0)

plato_l = mixer.Sound('./sounds/plato crash.mp3')
plato_l.set_volume(2.0)
plato_r = mixer.Sound('./sounds/plato splash.mp3')
plato_r.set_volume(2.0)

bombo = mixer.Sound('./sounds/bombo.mp3')
bombo.set_volume(4.0)

tom_l = mixer.Sound('./sounds/tom 1.mp3')
tom_l.set_volume(2.0)
tom_b = mixer.Sound('./sounds/tom base 1.mp3')
tom_b.set_volume(2.0)



blue_min: np.ndarray = np.array([80,60,60],np.uint8)  
blue_max: np.ndarray = np.array([180,200,200],np.uint8) 

red_min: np.ndarray = np.array([45,155,100],np.uint8)
red_max: np.ndarray = np.array([54,250,120],np.uint8)

right_p = mixer.Channel(1)
left_p = mixer.Channel(2)

l_val = 0


def is_Mayor_than(percent: float, num_1: int, num_2: int) -> bool:
    return (num_1 >= percent * num_2)

def gen_UI(frame: np.ndarray, capa: float,Color: tuple, orig: tuple,fin: tuple)->None:
    cv2.rectangle(frame,orig,fin,Color,2)
    cv2.putText(frame,f"A: {capa }",(0,20),0,0.5,Color,cv2.LINE_4)

def calc_Pend(Y1:float,Y2:float,X1:float,X2:float) -> float:
    pend:int = 0
    try:
        pend:float = np.arctan(
            ((Y2-Y1)/(X2-X1))
            ) * (180/np.pi)
    except ZeroDivisionError:
        pend = 0
    return pend

def process_Color(ROI: np.ndarray, blue:bool, *args):
    
    global blue_min,blue_max,red_min,red_max
    min = blue_min.copy() 
    if (not blue):
        min = red_min.copy()
        
    max = blue_max.copy() 
    if (not blue):
        max =  red_max.copy()
        

    mask = cv2.inRange(ROI.copy(),min,max)
    mask = cv2.medianBlur(mask.copy(),5)

    cv2.imshow(("blue" if blue else "red") + args[0], mask.copy())
    cont = sorted( 
        cv2.findContours(mask.copy(),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)[0],
        key=cv2.contourArea,
        reverse=True)[:]
    if not cont:
        return -1
    
    x,y,w,h = cv2.boundingRect(cont[0])
    if(abs((x-w) * (y-h) / 2 ) > 100):
        pend = calc_Pend(y,h,x,w)
    else:
        return -1
    return pend

    


def getROI(frame, row,col):
    frame_rows = frame.shape[0]//5
    frame_cols = frame.shape[1]//5
    
    ROI_HSV:np.ndarray = frame[
        row*frame_rows:(1+row)*frame_rows,
        col*frame_cols:(1+col)*frame_cols]
    
    val:int = 0 
    pend_blue = process_Color(ROI_HSV.copy(),True,"%d,%d"%(row,col))
    if  (pend_blue != -1 and abs(pend_blue) < 20) :
        val += 1 
    pend_red = process_Color(ROI_HSV.copy(),False,"%d,%d"%(row,col))
    if  (pend_red != -1 and abs(pend_red) < 20):
        val += 2 
    return val, row*frame_rows,(1+row)*frame_rows, col*frame_cols,(1+col)*frame_cols

def playsound(sound:mixer.Sound):
    global right_p,left_p
    if(not right_p.get_busy()):
        right_p = sound.play()
    elif(not left_p.get_busy()):
        left_p = sound.play()

def playinstrument(sound:mixer.Sound, frame:np.ndarray,frameshow, row,col)->None:
    global l_val
    value, x,w,y,h  = getROI(frame.copy(),row,col)
    val = value & (~l_val)
    if (val == 1):

        frameshow = cv2.rectangle(frameshow,(y,x),(h,w),(255,0,0),2)
        playsound(sound)

    elif (val == 2):

        frameshow = cv2.rectangle(frameshow,(y,x),(h,w),(0,0,255),2)
        playsound(sound)
    elif (val == 3):

        frameshow = cv2.rectangle(frameshow,(y,x),(h,w),(0,255,0),2)
        playsound(sound)
        playsound(sound)
    else:

        frameshow = cv2.rectangle(frameshow,(y,x),(h,w),(255,255,255),2)
    
    l_val = val


def process_Camara():
     # Select the current frame
    print("Iniciando camara")
    
    camera = cv2.VideoCapture(0)
    ret, frame = camera.read()
    key: str = ""
    

    while(key != ord("q")):
        ret, frame = camera.read()
        frame = cv2.flip(frame,1)
        frameshow = frame.copy()
        frame = cv2.cvtColor(frame.copy(),cv2.COLOR_BGR2HSV)

        playinstrument(plato_l,frame.copy(),frameshow,1,1)
        playinstrument(plato_r,frame.copy(),frameshow,1,3)

        playinstrument(drum_snare,frame.copy(),frameshow,3,2)
        
        playinstrument(drum_hat,frame.copy(),frameshow,2,0)
        playinstrument(bombo,frame.copy(),frameshow,4,3)
        playinstrument(tom_l,frame.copy(),frameshow,2,2)
        playinstrument(tom_b,frame.copy(),frameshow,3,4)
        
        cv2.imshow('Output',frameshow)
        key = cv2.waitKey(1) & 0xFF
    cv2.destroyAllWindows()

def main(mean_B = None,mean_R = None,sense_b:float = 0,sense_r:float=0):
    global blue_min,blue_max,red_min,red_max
    
    if mean_B != None:
        array_b = np.array(mean_B)
        blue_min = (array_b - [180 * sense_b, 255 * sense_b, 255*sense_b] ).astype("uint8")
        blue_max = (array_b + [180 * sense_b, 255 * sense_b, 255*sense_b] ).astype("uint8")

        

    if mean_R != None:
        array_r = np.array(mean_R)
        red_min = (array_r - [180 * sense_r, 255 * sense_r, 255*sense_r] ).astype("uint8")
        red_max = (array_r + [180 * sense_r, 255 * sense_r, 255*sense_r] ).astype("uint8")

    process_Camara()

if __name__ == "__main__":
    
    main()
	