import cv2 as cv
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

h_min = 24
h_max = 35 
s_min = 54
s_max = 255
v_min = 100
v_max = 255

clip_limit = 24.0
grid_size = (4, 4)
area_t = 250

for entry in Path("images").iterdir():
    img = cv.imread(str(entry))

    #get the lab version of the picture
    lab = cv.cvtColor(img, cv.COLOR_BGR2LAB)
    
    #apply clahe to only the light part of the picture, to brighten up the pic
    l, a, b = cv.split(lab)
    clahe = cv.createCLAHE(clipLimit=24.0, tileGridSize=(4, 4))
    clahe_l = clahe.apply(l)

    #merge back to get brightened pic
    clahe_img = cv.merge((clahe_l, a, b))

    #get back bgr image
    img_enhanced = cv.cvtColor(clahe_img, cv.COLOR_LAB2BGR)

    # img_resized = cv.resize(img, None, fx=0.15, fy=0.15)
    # cv.imshow("img", img_resized)
    # cv.waitKey(0)
    
    # lab_resized = cv.resize(clahe_img, None, fx=0.15, fy=0.15)
    # cv.imshow("lab", lab_resized)
    # cv.waitKey(0)
    
    # l_resized = cv.resize(l, None, fx=0.15, fy=0.15)
    # cv.imshow("l", l_resized)
    # cv.waitKey(0)

    # clahe_l_resized = cv.resize(clahe_l, None, fx=0.15, fy=0.15)
    # cv.imshow("l_clahe", clahe_l_resized)
    # cv.waitKey(0)

    # clahe_img_resized = cv.resize(clahe_img, None, fx=0.15, fy=0.15)
    # cv.imshow("clahe_img", clahe_img)
    # cv.waitKey(0)

    # img_enhanced_resized = cv.resize(img_enhanced, None, fx=0.15, fy=0.15)
    # cv.imshow("enhanced", img_enhanced_resized)
    # cv.waitKey(0)

    #get the hsv image
    img_hsv = cv.cvtColor(img_enhanced, cv.COLOR_BGR2HSV)

    #mask everything except the tape's color range
    lower = np.array([h_min, s_min, v_min])
    upper = np.array([h_max, s_max, v_max])
    mask = cv.inRange(img_hsv, lower, upper)

    # mask_resized = cv.resize(mask, None, fx=0.15, fy=0.15)
    # cv.imshow("mask", mask_resized)
    # cv.waitKey(0)

    #morph the image so that tiny unmasked areas are removed and only significant regions remain
    kernel = cv.getStructuringElement(cv.MORPH_ELLIPSE, (11, 11))
    morphed_mask = cv.morphologyEx(mask, cv.MORPH_OPEN, kernel)
    morphed_mask_2 = cv.morphologyEx(morphed_mask, cv.MORPH_CLOSE, kernel)

    # morphed_mask_resized = cv.resize(morphed_mask, None, fx=0.15, fy=0.15)
    # cv.imshow("morphed_mask", morphed_mask_resized)
    # cv.waitKey(0)

    # morphed_mask_2_resized = cv.resize(morphed_mask_2, None, fx=0.15, fy=0.15)
    # cv.imshow("morphed_mask_2", morphed_mask_2_resized)
    # cv.waitKey(0)

    #find the contours in the mask
    contours, hierarchy = cv.findContours(morphed_mask_2, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE)


    img_with_line = img.copy()
    if contours:
        all_points = []
        
        #find the line of best fit in the contour
        for cnt in contours:
            if (cv.contourArea(cnt) > area_t):
                #remove the redundant dimension
                all_points.append(cnt.reshape(-1, 2))

        if len(all_points) > 0:
            # Stack all points into one big (N, 2) array
            combined_points = np.vstack(all_points)
            
            #we will now try to solve for A and B in the equation:
            #x = Ay+B
            N = combined_points.shape[0]
            A = np.empty((N, 2))
            #y values
            A[:, 0] = combined_points[:, 1]
            #assign the constant as 1
            A[:, 1] = 1
            
            #x values
            B = combined_points[:, 0]

            coeffs, _, _, _ = np.linalg.lstsq(A, B, rcond=None)
            a, b = coeffs       

            height_img, width_img = img.shape[:2]
    
            y1 = 0
            x1 = int(a * y1 + b)
            
            y2 = height_img
            x2 = int(a * y2 + b)

            cv.line(img_with_line, (x1, y1), (x2, y2), (0, 255, 0), 5)

                                          
    
    #if code has run previously, delete old masks
    path_to_store = "imagesMod/"+str(entry.stem)+"_mask.png"
    file_path = Path(path_to_store)
    if file_path.exists():
        file_path.unlink()

    height_img, width_img = img.shape[:2]
    center_x = width_img // 2
    center_y = height_img // 2

    cl_red = 0
    cl_green = 0
    cl_blue = 0
    label = "DefaultString"

    if(a*center_y + b > center_x):
        cl_red = 255
        label = "OUTSIDE"
    else:
        cl_green = 255
        label = "INSIDE"

    cv.rectangle(img_with_line, (0, 0), (width_img, height_img), (cl_blue, cl_green, cl_red), 50)
    cv.putText(img_with_line, label, (50, 100), 
           cv.FONT_HERSHEY_SIMPLEX, 2, (cl_blue, cl_green, cl_red), 5)
    #add the new masks to folder
    cv.imwrite(path_to_store, img_with_line)

