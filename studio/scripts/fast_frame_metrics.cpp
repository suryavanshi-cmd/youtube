// fast_frame_metrics.cpp — High-speed C++17 frame luminance, contrast & black-frame QC inspector.
// Compile: g++ -O2 -std=c++17 studio/scripts/fast_frame_metrics.cpp -o build/fast_frame_metrics
// Usage:   ffmpeg -v error -i frame.png -f image2pipe -vcodec ppm - | ./build/fast_frame_metrics
#include <cmath>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>

int main() {
    std::string magic;
    int w = 0, h = 0, maxval = 0;
    if (!(std::cin >> magic >> w >> h >> maxval) || magic != "P6" || w <= 0 || h <= 0) {
        std::cerr << "{\"ok\":false,\"error\":\"expected binary PPM (P6) on stdin\"}\n";
        return 1;
    }
    std::cin.get();  // single whitespace byte after header
    const size_t n_pixels = static_cast<size_t>(w) * static_cast<size_t>(h);
    std::vector<uint8_t> buf(n_pixels * 3);
    std::cin.read(reinterpret_cast<char*>(buf.data()), static_cast<std::streamsize>(buf.size()));

    double sum = 0.0, sum_sq = 0.0;
    size_t clipped_white = 0, pure_black = 0;
    for (size_t i = 0; i < n_pixels; ++i) {
        const double r = buf[i * 3 + 0] / 255.0;
        const double g = buf[i * 3 + 1] / 255.0;
        const double b = buf[i * 3 + 2] / 255.0;
        const double luma = 0.2126 * r + 0.7152 * g + 0.0722 * b;
        sum += luma;
        sum_sq += luma * luma;
        if (luma < 0.02) ++pure_black;
        if (luma > 0.98) ++clipped_white;
    }
    const double mean = sum / static_cast<double>(n_pixels);
    const double std_dev = std::sqrt(std::max(0.0, (sum_sq / static_cast<double>(n_pixels)) - mean * mean));
    const double black_ratio = static_cast<double>(pure_black) / static_cast<double>(n_pixels);
    const double white_ratio = static_cast<double>(clipped_white) / static_cast<double>(n_pixels);
    const bool ok = (black_ratio < 0.92) && (white_ratio < 0.85) && (std_dev > 0.04);

    std::cout << "{\"ok\":" << (ok ? "true" : "false")
              << ",\"width\":" << w << ",\"height\":" << h
              << ",\"mean_luma\":" << mean
              << ",\"contrast_std\":" << std_dev
              << ",\"black_ratio\":" << black_ratio
              << ",\"white_ratio\":" << white_ratio << "}\n";
    return ok ? 0 : 2;
}
