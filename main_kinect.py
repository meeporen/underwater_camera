#!/usr/bin/env python
import sys
import os
from gui import *
from kinect import depth2PointCloud
import freenect
import frame_convert2

def process_images():
    
    window = CvWindow()

    while True:

        rgb_image = freenect.sync_get_video()[0]
       
        depth = freenect.sync_get_depth()[0]

        raw_depth_mat = depth
        print(raw_depth_mat[0][2])
        for pix in raw_depth_mat:
            pix[0] = raw_depth_to_meters(pix[0]) * 10
            pix[1] = raw_depth_to_meters(pix[1]) * 10
            pix[2] = raw_depth_to_meters(pix[2]) * 10
        print(raw_depth_mat[0][2])

        rows = [depth[i, :] for i in range(depth.shape[0])]
        cols = [depth[:, i] for i in range(depth.shape[1])]
        depthpoints = depth2PointCloud(depth)
        dst = calc_dist(depthpoints, window.measurePoints)
        window.show(rgb_image, dst)

def raw_depth_to_meters(raw_depth):
    if raw_depth < 2047:
        return 1.0 / (raw_depth * -0.0030711016 + 3.3309495161)
    else:
        return 0

def depth2xyzuv(depth, u=None, v=None):
    if u is None or v is None:
        u,v = np.mgrid[:480,:640]  
    C = np.vstack((u.flatten(), v.flatten(), depth.flatten(), 0*u.flatten()+1))
    X,Y,Z,W = np.dot(xyz_matrix(),C)
    X,Y,Z = X/W, Y/W, Z/W
    xyz = np.vstack((X,Y,Z)).transpose()
    xyz = xyz[Z<0,:]
    return xyz

def xyz_matrix():
  fx = 5.942143
  fy = 5.910405
  a = -0.0030711
  b = 3.3309495
  cx = 3.39307
  cy = 2.42739
  mat = np.array([[1/fx, 0, 0, -cx/fx],
                  [0, -1/fy, 0, cy/fy],
                  [0,   0, 0,    -1],
                  [0,   0, a,     b]])
  return mat

if __name__ == '__main__':
    process_images()
