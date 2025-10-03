#!/usr/bin/env python
# coding: utf-8

# In[ ]:


# 批运算代码

import os
import cv2
import numpy as np
import multiprocessing

# sky
def process_image(input_path, output_path, target_color):
    image = cv2.imread(input_path)
    hsv_image = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

    lower_color = target_color - np.array([10, 50, 50])  # 色相下界
    upper_color = target_color + np.array([10, 255, 255])  # 色相上界

    mask = cv2.inRange(hsv_image, lower_color, upper_color)

    result_image = np.zeros_like(image)
    result_image[mask > 0] = [255, 255, 255]

    cv2.imwrite(output_path, result_image)

def muti_process(input_folder_path, output_folder_path, target_color,processes=8):
    if not os.path.exists(output_folder_path):
        os.makedirs(output_folder_path)

    # 遍历文件夹中的图像文件
    pool = multiprocessing.Pool(processes)
    for filename in os.listdir(input_folder_path):
        if filename.endswith(('.jpg', '.jpeg', '.png')):
            input_path = os.path.join(input_folder_path, filename)
            output_path = os.path.join(output_folder_path, filename)
            pool.apply_async(process_image, (input_path, output_path, target_color))
            print(f"Converted {filename}")
    pool.close()
    pool.join()


if __name__ == "__main__":
    file_path = r"E:\0-Data\0-BJ5 BSV\0_Segmentation"  # 替换为你的桌面路径
    # input_folder = os.path.join(file_path, "test 201707_13720_1")  # 替换为文件夹A的路径
    # output_folder = os.path.join(file_path, "test 201707_13720_mp")  # 输出文件夹路径
    input_folder1 = os.path.join(file_path, "3-Fisheye 201706_10097")  # 替换为文件夹A的路径
    output_folder1 = os.path.join(file_path, "4-Black Fisheye 201706_10097")  # 输出文件夹路径
    input_folder2 = os.path.join(file_path, "3-Fisheye 201707_13720")  # 替换为文件夹A的路径
    output_folder2 = os.path.join(file_path, "4-Black Fisheye 201707_13720")  # 输出文件夹路径
    input_folder3 = os.path.join(file_path, "3-Fisheye 201901_10000")  # 替换为文件夹A的路径
    output_folder3 = os.path.join(file_path, "4-Black Fisheye 201901_10000")  # 输出文件夹路径
    input_folder4 = os.path.join(file_path, "3-Fisheye 201902_13714")  # 替换为文件夹A的路径
    output_folder4 = os.path.join(file_path, "4-Black Fisheye 201902_13714")  # 输出文件夹路径
    # 设置目标颜色的 HSV 值
    target_color = np.array([90, 248, 230])

    processes  = 20

    import time
    t1 = time.strftime('%Y-%m-%d %H:%M:%S',time.localtime())
    # muti_process(input_folder,output_folder,target_color,processes)
    muti_process(input_folder1,output_folder1,target_color,processes)
    muti_process(input_folder2, output_folder2, target_color, processes)
    muti_process(input_folder3,output_folder3,target_color,processes)
    muti_process(input_folder4, output_folder4, target_color, processes)
    t2 = time.strftime('%Y-%m-%d %H:%M:%S',time.localtime())
    print(t1," - ",t2)

