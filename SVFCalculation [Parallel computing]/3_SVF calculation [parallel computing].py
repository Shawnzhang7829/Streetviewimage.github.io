#!/usr/bin/env python
# coding: utf-8

# In[ ]:


# 批运算代码

import os
import pandas as pd
import numpy as np
import cv2
import multiprocessing

# sky
# openCV统计某一圆环区域内的白色像素数量

# 返回圆环掩膜遮挡下的原图像
def draw_ring(image, center, inner_radius, outer_radius):
    mask = np.zeros_like(image)
    cv2.circle(mask, center, outer_radius, (255), -1)
    cv2.circle(mask, center, inner_radius, (0), -1)
    result = cv2.bitwise_and(image, mask)
    return result

def calculate_sky_view_factor(image_path, output_file_path, n):
    filename = image_path.split("/")[-1].split("\\")[-1]

    # 读取鱼眼照片
    img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)

    # 获取图像的宽度和高度
    height, width = img.shape

    # 计算中心点坐标
    center_x, center_y = width // 2, height // 2
    #     print(center_x, center_y)

    # 计算每个环形圈的宽度（环形宽度）
    ring_width = width // (2 * n)
    #     print(ring_width)

    # 初始化天空像素点和总像素点数
    sky_pixels = 0
    total_pixels = 0

    # 遍历每个环形圈，计算其贡献
    for i in range(n):
        # 计算当前环形圈的半径
        outer_radius = ring_width * (i + 1)
        inner_radius = ring_width * i

        # 创建一个环形的掩膜图像
        ring_img = draw_ring(img, (center_x, center_y), inner_radius, outer_radius)
        # 统计圆环掩膜中白色像素数量
        sky_pixels_ring = np.sum(ring_img == 255)
        #         print(sky_pixels_ring)

        # 创建一个空白的掩膜图像
        mask1 = np.zeros_like(img)
        # 在建立内圆和外圆并赋以白色
        cv2.circle(mask1, (center_x, center_y), outer_radius, (255), -1)
        cv2.circle(mask1, (center_x, center_y), inner_radius, (0), -1)
        # 统计圆环总像素数量
        total_pixels_ring = np.sum(mask1 == 255)
        #         print(total_pixels_ring)

        # 计算pi/ti
        sky_ratio_ring = sky_pixels_ring / total_pixels_ring
        #         print(i,sky_ratio_ring)

        # 累加到总的天空像素点和总像素点数【按公式】
        sky_pixels += sky_ratio_ring * np.sin((np.pi * (2 * i + 1)) / (2 * n))
        #         print(i,sky_pixels)
        total_pixels += total_pixels_ring

    # 计算天空视因子【按公式】
    sky_view_factor = np.pi * sky_pixels / (2 * n)

    data = {'Image_File': [], 'Sky_View_Factor': [], 'Total_Pixels': []}

    data['Image_File'].append(filename)
    data['Sky_View_Factor'].append(sky_view_factor)
    data['Total_Pixels'].append(total_pixels)

    df = pd.DataFrame(data)
    df.to_csv(output_file_path, index=False)

def muti_process(input_folder_path,output_folder,n,processes=8):
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    pool = multiprocessing.Pool(processes)

    for filename in os.listdir(input_folder_path):
        if filename.endswith(('.jpg', '.jpeg', '.png')):
            image_path = os.path.join(input_folder_path, filename)

            filename_without_suffix = os.path.splitext(filename)[0] # 文件名去掉后缀
            filename_with_suffix = filename_without_suffix + ".csv"
            output_file_path = os.path.join(output_folder, filename_with_suffix)

            pool.apply_async(calculate_sky_view_factor,(image_path,output_file_path,n))
            print(f"Converted {filename}")
    pool.close()
    pool.join()


if __name__ == "__main__":
    file_path = r"E:\0-Data\0-BJ5 BSV\0_Segmentation"  # 替换为你的桌面路径
    input_folder_path2 = os.path.join(file_path, "4-Black Fisheye 201902_13714")  # 替换为文件夹A的路径
    folder_name = "5-SVF 201902_13714" # 输出文件夹路径
    output_folder_path2 = os.path.join(file_path, folder_name)

    # 设置环数
    n = 80
    # 设置进程数
    processes = 20

    import time
    t1 = time.strftime('%Y-%m-%d %H:%M:%S',time.localtime())
    muti_process(input_folder_path2,output_folder_path2,n,processes)

    # 获取文件夹中所有CSV文件的文件名列表
    csv_files = [file for file in os.listdir(output_folder_path2) if file.endswith('.csv')]

    # 如果文件夹中存在CSV文件
    if csv_files:
        # 读取第一个CSV文件，创建一个包含所有CSV文件的DataFrame
        combined_df = pd.read_csv(os.path.join(output_folder_path2, csv_files[0]))

        # 循环读取和合并其他CSV文件
        for file in csv_files[1:]:
            file_path = os.path.join(output_folder_path2, file)
            df = pd.read_csv(file_path)
            combined_df = combined_df.append(df, ignore_index=True)

        csv_name = folder_name + '.csv'
        output_csv_path2 = os.path.join(output_folder_path2,csv_name)
        # 将合并后的DataFrame保存为新的CSV文件
        combined_df.to_csv(output_csv_path2, index=False)

        print(f"成功合并 {len(csv_files)} 个CSV文件到 {output_folder_path2}")
    else:
        print("文件夹中没有CSV文件.")

    t2 = time.strftime('%Y-%m-%d %H:%M:%S',time.localtime())
    print(t1," - ",t2)

