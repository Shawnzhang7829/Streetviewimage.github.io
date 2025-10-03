#!/usr/bin/env python
# coding: utf-8

# In[ ]:


# 批运算代码

import os
import cv2
import numpy as np
import multiprocessing

def extract_content(file_name):
    # 找到最后一个下划线和 ".jpg" 的索引
    last_underscore_index = file_name.rfind("_")
    jpg_index = file_name.rfind(".jpg")

    if last_underscore_index != -1 and jpg_index != -1:
        # 提取介于最后一个下划线和 ".jpg" 之间的内容
        extracted_content = file_name[last_underscore_index + 1:jpg_index]
        return extracted_content
    else:
        return None

def streetview_to_fisheye(streetview_img, fisheye_size):
    streetview_height, streetview_width = streetview_img.shape[:2]
    fisheye_height, fisheye_width = fisheye_size
    
    fisheye_img = np.zeros((fisheye_height, fisheye_width, 3), dtype=np.uint8)
    
    fisheye_cx = fisheye_width // 2
    fisheye_cy = fisheye_height // 2
    fisheye_max_radius = min(fisheye_cx, fisheye_cy)
    
    for y in range(fisheye_height):
        for x in range(fisheye_width):
            radius = np.sqrt((x - fisheye_cx)**2 + (y - fisheye_cy)**2)
            
            if radius < fisheye_max_radius:
                theta = np.arctan2(y - fisheye_cy, x - fisheye_cx) + np.pi
                phi = (radius / fisheye_max_radius) * (np.pi / 2)
                
                streetview_x = int((theta / (2 * np.pi)) * streetview_width)
                streetview_y = int((phi / (np.pi / 2)) * streetview_height)  # 注意这里需要乘以2
                
                # 确保索引不超出街景图像的尺寸范围
                streetview_x = max(min(streetview_x, streetview_width - 1), 0)
                streetview_y = max(min(streetview_y, streetview_height - 1), 0)
                
                fisheye_img[y, x] = streetview_img[streetview_y, streetview_x]
    
    return fisheye_img

def single_process(input_path,output_path, fisheye_size):
    filename = input_path.split("/")[-1].split("\\")[-1]
    streetview_img = cv2.imread(input_path) # 读取街景图像
    upper_half_streetview = streetview_img[:streetview_img.shape[0] // 2, :] # 只使用街景图像的上半部分
    fisheye_img = streetview_to_fisheye(upper_half_streetview, fisheye_size) # 将街景图像的上半部分转换为鱼眼图像
    fisheye_img = cv2.flip(fisheye_img, 1) # 水平镜像鱼眼图
            
    # 按方位角旋转鱼眼
    # 提取方位角
    azimuth = extract_content(input_path)
    angle = 180.0 + float(azimuth) 
    # 车辆的行进方向为鱼眼图像的180度方向,θ为方位角即车辆行进方向与与北向夹角，观察鱼眼图可知180 + θ为鱼眼图中的正北向角度，需要旋转回0度
          
    # 计算旋转矩阵（逆时针方向旋转）
    fisheye_height, fisheye_width = fisheye_img.shape[:2]
    rotation_matrix = cv2.getRotationMatrix2D((fisheye_width / 2, fisheye_height / 2), angle, 1)
    # 应用旋转
    fisheye_img = cv2.warpAffine(fisheye_img, rotation_matrix, (fisheye_width, fisheye_height))

    cv2.imwrite(output_path, fisheye_img)
    print(f"Converted {filename}")

def muti_process(input_folder,output_folder,fisheye_size,processes=8):
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    filenames = os.listdir(input_folder)

    pool = multiprocessing.Pool(processes)
    for i in range(len(filenames)):
        filename = filenames[i]
        if filename.lower().endswith(('.jpg', '.jpeg', '.png')):
            input_path = os.path.join(input_folder, filename)
            output_path = os.path.join(output_folder, filename)
            pool.apply_async(single_process,  (input_path,output_path, fisheye_size))
    pool.close()
    pool.join()


if __name__ == "__main__":
    file_path = r"E:\0-Data\0-BJ5 BSV\0_Segmentation"  # 替换为你的桌面路径
    input_folder1 = os.path.join(file_path, "cut 201902_13714")  # 替换为文件夹A的路径
    output_folder1 = os.path.join(file_path, "Fisheye 201902_13714")  # 输出文件夹路径
    fisheye_size = (800, 800)  # 鱼眼图像大小

    processes  = 20

    import time
    t1 = time.strftime('%Y-%m-%d %H:%M:%S',time.localtime())
    muti_process(input_folder1,output_folder1,fisheye_size,processes)
    t2 = time.strftime('%Y-%m-%d %H:%M:%S',time.localtime())
    print(t1," - ",t2)

