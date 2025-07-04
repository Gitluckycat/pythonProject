import cv2
import mahotas as mh
import numpy as np
from skimage.feature import local_binary_pattern
from skimage import measure
from skimage import morphology

def convert_to_grayscale(image):
    # 确保图像是灰度图，如果图像是彩色的，则转换为灰度图
    if len(image.shape) == 3:  # 如果是彩色图像 (H, W, C)
        image = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)  # 转换为灰度图
    return image

def get_hu_moments(images):
    hu_features_list = []
    # 遍历批次中的每个图像
    for img in images:
        # 调整维度顺序：从 (C, H, W) 转换为 (H, W, C)
        img = np.transpose(img, (1, 2, 0))  # 转换为 (H, W, C)
        # 转换为灰度图
        gray = convert_to_grayscale(img)
        # 确保图像是 8 位数据类型 (uint8)
        gray = np.uint8(gray)  # 转换为8位无符号整数
        # 二值化处理
        _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        # 计算轮廓
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if len(contours) == 0:
            hu_features = np.zeros(7)
        else:
            # 计算Hu矩
            cnt = max(contours, key=cv2.contourArea)
            moments = cv2.moments(cnt)
            hu = cv2.HuMoments(moments)
            # 对数变换
            hu_features = -np.sign(hu) * np.log10(np.abs(hu) + 1e-9)
            hu_features = hu_features.flatten()
        hu_features_list.append(hu_features)
    return np.array(hu_features_list)

def get_lbp_features(image_batch, radius=1, points=8):
    lbp_features_list = []
    for image in image_batch:
        # 确保图像是三维，若不是则调整
        image = np.transpose(image, (1, 2, 0)) if image.shape[0] == 3 else image
        image = convert_to_grayscale(image)  # 转换为灰度图
        lbp = local_binary_pattern(image, points, radius, method="uniform")
        lbp_hist = np.histogram(lbp.ravel(), bins=int(lbp.max() + 1), range=(0, int(lbp.max() + 1)))
        lbp_features_list.append(lbp_hist[0])

    return np.array(lbp_features_list)

def get_haralick_features(image_batch):
    haralick_features_list = []
    for image in image_batch:
        # 确保图像是三维，若不是则调整
        image = np.transpose(image, (1, 2, 0)) if image.shape[0] == 3 else image
        image = convert_to_grayscale(image)  # 转换为灰度图
        haralick = mh.features.haralick(image, ignore_zeros=False,
                                        preserve_haralick_bug=False, compute_14th_feature=False).flatten()
        haralick_features_list.append(haralick)

    return np.array(haralick_features_list)

def get_zernike_moments(image_batch, radius=20, degree=8):
    zernike_moments_list = []
    for image in image_batch:
        # 确保图像是三维，若不是则调整
        image = np.transpose(image, (1, 2, 0)) if image.shape[0] == 3 else image
        image = convert_to_grayscale(image)  # 转换为灰度图
        zernike_moments = mh.features.zernike_moments(image, radius=radius, degree=degree)
        zernike_moments_list.append(zernike_moments)

    return np.array(zernike_moments_list)

def get_minor_major_ratio(image_batch):
    ratios = []
    for image in image_batch:
        # 确保图像是三维，若不是则调整
        image = np.transpose(image, (1, 2, 0)) if image.shape[0] == 3 else image
        image = convert_to_grayscale(image)  # 转换为灰度图
        image = image.copy()
        imagethr = np.where(image > np.mean(image), 0., 1.0)
        imdilated = morphology.dilation(imagethr, np.ones((4, 4)))
        label_list = measure.label(imdilated)
        label_list = imagethr * label_list
        region_list = measure.regionprops(label_list)

        if len(region_list) > 0:
            maxregion = max(region_list, key=lambda x: x.area)
            ratio = maxregion.minor_axis_length / maxregion.major_axis_length if maxregion.major_axis_length > 0 else 0.0
            ratios.append(ratio)
        else:
            ratios.append(0.0)

    return np.array(ratios)
