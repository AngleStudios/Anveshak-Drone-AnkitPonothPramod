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
    int area_t = 250;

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

        cv::Mat kernel = cv::getStructuringElement(cv::MORPH_RECT, cv::Size(11,11));

        cv::morphologyEx(mask, mask, cv::MORPH_OPEN, kernel);
        cv::morphologyEx(mask, mask, cv::MORPH_CLOSE, kernel);

        std::vector<std::vector<cv::Point>> contours;
        cv::findContours(mask, contours, cv::RETR_EXTERNAL, cv::CHAIN_APPROX_SIMPLE);

        // --- DISPLAY LOGIC ---
        
        cv::Mat resized_img;
        cv::Mat resized_mask;
        
        // Resize for viewing
        cv::resize(mask, resized_mask, cv::Size(), 0.15, 0.15);

        cv::imshow("Binary Mask", resized_mask);
        std::vector<cv::Point> allPoints;

        for (size_t i = 0; i < contours.size(); i++) {
            double area = cv::contourArea(contours[i]);

            // Ignore tiny noise blobs
            if (area > 250) {   // tune this threshold
                allPoints.insert(allPoints.end(),
                                contours[i].begin(),
                                contours[i].end());
            }
        }

        // --- NEW CURVE FITTING LOGIC ---
        
        // We need enough points to fit a curve (minimum 3 for a quadratic)
        if (allPoints.size() > 3) {
            int N = allPoints.size();
            
            // Set up matrices for the equation: A * coeffs = B
            cv::Mat A(N, 4, CV_64F);
            cv::Mat B(N, 1, CV_64F);
            
            for (int i = 0; i < N; i++) {
                double px = allPoints[i].x;
                double py = allPoints[i].y;
                
                // We fit x as a function of y (x = a*y^2 + b*y + c)
                // This is best for vertical-ish boundaries. 
                int num_of_coefficients = 4;
                for (int j = num_of_coefficients-1; j >=0; j--) {
                    A.at<double>(i, num_of_coefficients-1-j) = double(std::pow(py, j));
                }
                
                B.at<double>(i, 0) = px;      // x
            }

            // Solve for the coefficients [a, b, c]
            cv::Mat coeffs;
            cv::solve(A, B, coeffs, cv::DECOMP_SVD);
            
            double a = coeffs.at<double>(0);
            double b = coeffs.at<double>(1);
            double c = coeffs.at<double>(2);
            double d = coeffs.at<double>(3);

            // Generate points along the new curved line
            std::vector<cv::Point> curvePoints;
            
            // Step through the Y axis of the image and calculate X
            for (int y = 0; y < img.rows; y += 10) { // Calculate a point every 10 pixels
                int x = cvRound(a*std::pow(y, 3) + b*std::pow(y, 2) + c*y + d);
                
                // Only keep points that actually fall within the image bounds
                if (x >= 0 && x < img.cols) {
                    curvePoints.push_back(cv::Point(x, y));
                }
            }

            // Draw ALL contours (blue) - optional, for debugging
            cv::drawContours(img, contours, -1, cv::Scalar(255, 0, 0), 2);

            // Draw the fitted curve (green, 4px thick) using polylines
            if (!curvePoints.empty()) {
                // polylines takes a vector of vectors, so we wrap curvePoints in {}
                std::vector<std::vector<cv::Point>> paths = { curvePoints };
                cv::polylines(img, paths, false, cv::Scalar(0, 255, 0), 4);
            }
        }


        cv::resize(img, resized_img, cv::Size(), 0.15, 0.15);
        cv::imshow("Original with Fit Line", resized_img);
        cv::waitKey(0);
    }
    return 0;
}