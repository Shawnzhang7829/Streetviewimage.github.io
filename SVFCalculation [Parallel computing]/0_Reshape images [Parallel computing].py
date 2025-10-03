#!/usr/bin/env python
# coding: utf-8

# In[ ]:


# 批运算代码

import os
import cv2
import multiprocessing


def crop_image(image_path, output_path, crop_size):
    filename = image_path.split("/")[-1].split("\\")[-1]

    img = cv2.imread(image_path)
    height, width, _ = img.shape

    left = crop_size
    top = crop_size
    right = width - crop_size
    bottom = height - crop_size

    cropped_img = img[top:bottom, left:right]

    cv2.imwrite(output_path, cropped_img)
    print(f"Converted {filename}")

def muti_process(input_folder,output_folder,crop_size,processes=8):
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    pool = multiprocessing.Pool(processes)

    # 遍历文件夹中的图像文件
    for filename in os.listdir(input_folder):
        if filename.lower().endswith(('.jpg', '.jpeg', '.png')):
            image_path = os.path.join(input_folder, filename)
            output_path = os.path.join(output_folder, filename)
            pool.apply_async(crop_image,(image_path, output_path, crop_size))
            print(f"Converted {filename}")
    pool.close()
    pool.join()


if __name__ == "__main__":
    file_path = r"E:\0-Data\0-BJ5 BSV\0_Segmentation"  # 替换为你的桌面路径
    input_folder1 = os.path.join(file_path, "a-test 201707_13720")  # 替换为文件夹A的路径
    output_folder1 = os.path.join(file_path, "b-test 201707_13720_cut")  # 输出文件夹路径
    crop_size = 40

    processes = 20

    import time
    t1 = time.strftime('%Y-%m-%d %H:%M:%S',time.localtime())
    muti_process(input_folder1,output_folder1,crop_size,processes)
    t2 = time.strftime('%Y-%m-%d %H:%M:%S',time.localtime())
    print(t1," - ",t2)

