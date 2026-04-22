#include <iostream>
#include <filesystem>
#include "opencv2/imgproc.hpp"
#include "opencv2/imgcodecs.hpp"
#include "opencv2/highgui.hpp"

int main() {
    int h_min = 24;
    int h_max = 35;
    int s_min = 54;
    int s_max = 255;
    int v_min = 100;
    int v_max = 255;

    int clip_limit = 24.0;
    int size_h = 4;


    for(const auto& entry : std::filesystem::directory_iterator("images")){
        std::string path = entry.path().string();

        cv::Mat img = cv::imread(path);

        cv::Mat mask;
        cv::Mat lab;
        cv::cvtColor(img, lab, cv::COLOR_BGR2Lab);
        std::vector<cv::Mat> channels;
        cv::split(lab, channels);
        cv::Ptr<cv::CLAHE> clahe = cv::createCLAHE();
        clahe->setClipLimit(clip_limit/10.0f);
        int tile = std::max(1, size_h);
        clahe->setTilesGridSize(cv::Size(tile,tile));
        clahe->apply(channels[0], channels[0]);
        cv::merge(channels, lab);

        cv::Mat enhanced;
        cv::cvtColor(lab, enhanced, cv::COLOR_Lab2BGR);
        cv::GaussianBlur(enhanced, enhanced, cv::Size(15,15), 0);

        if(img.empty()){
            std::cout<<"Could not read image in file: "<<path<<std::endl;
            return 0;
        }

        cv::Mat hsv;
        cv::cvtColor(enhanced, hsv, cv::COLOR_BGR2HSV);
        cv::Scalar lower(h_min, s_min, v_min);
        cv::Scalar upper(h_max, s_max, v_max);
        cv::inRange(hsv, lower, upper, mask);

        cv::Mat kernel = cv::getStructuringElement(cv::MORPH_RECT, cv::Size(9,9));

        cv::morphologyEx(mask, mask, cv::MORPH_OPEN, kernel);
        cv::morphologyEx(mask, mask, cv::MORPH_CLOSE, kernel);

        cv::Mat resized_img;
        cv::Mat resized_mask;
        cv::resize(img, resized_img, cv::Size(), 0.15, 0.15);
        cv::resize(mask, resized_mask, cv::Size(), 0.15, 0.15);

        imshow("Original", resized_img);
        imshow("Mask", resized_mask);

        cv::waitKey(0);
    }
    return 0;
}