// Kalem: çokgen dolgusu, kalınlığı değişen çizgi ve resim yerleştirme. Cairo ile, çağıranın verdiği piksel tamponuna çizer.
// Tampon: w×h, satır başına 4·w bayt, B G R X sırası (Cairo RGB24). Dönüşüm m = {xx, yx, xy, yy, x0, y0}:
//   ekran_x = xx·x + xy·y + x0,  ekran_y = yx·x + yy·y + y0.
// Derleme: c++ -O2 -shared -fPIC kalem.cpp $(pkg-config --cflags --libs cairo) -o kalem.so
#include <cairo.h>
#include <cmath>
#include <cstdint>

namespace {

struct Yuzey {
    cairo_surface_t *s;
    cairo_t *c;
    Yuzey(unsigned char *px, int w, int h, const double *m) {
        s = cairo_image_surface_create_for_data(px, CAIRO_FORMAT_RGB24, w, h, 4 * w);
        c = cairo_create(s);
        cairo_matrix_t M;
        cairo_matrix_init(&M, m[0], m[1], m[2], m[3], m[4], m[5]);
        cairo_set_matrix(c, &M);
    }
    ~Yuzey() {
        cairo_destroy(c);
        cairo_surface_flush(s);
        cairo_surface_destroy(s);
    }
    bool tamam() const { return cairo_status(c) == CAIRO_STATUS_SUCCESS; }
};

void renk(cairo_t *c, uint32_t v) {      // 0xRRGGBBAA
    cairo_set_source_rgba(c, (v >> 24) / 255., ((v >> 16) & 255) / 255., ((v >> 8) & 255) / 255., (v & 255) / 255.);
}

}  // namespace

extern "C" {

// n çokgeni sırayla boyar. pts: art arda x,y; say[i]: i. çokgenin nokta sayısı; rgba[i]: rengi.
// alfa < 1 ise hepsi önce ayrı katmana çizilir, katman tek seferde bindirilir (üst üste binen parçalar koyulaşmaz).
int dolgu(unsigned char *px, int w, int h, const double *pts, const uint32_t *say, const uint32_t *rgba, int n,
          const double *m, double alfa) {
    Yuzey y(px, w, h, m);
    cairo_t *c = y.c;
    if (alfa < 1) cairo_push_group(c);
    for (int i = 0; i < n; i++) {
        uint32_t k = say[i];
        if (k >= 3) {
            cairo_move_to(c, pts[0], pts[1]);
            for (uint32_t j = 1; j < k; j++) cairo_line_to(c, pts[2 * j], pts[2 * j + 1]);
            cairo_close_path(c);
            renk(c, rgba[i]);
            cairo_fill(c);
        }
        pts += 2 * k;
    }
    if (alfa < 1) {
        cairo_pop_group_to_source(c);
        cairo_paint_with_alpha(c, alfa < 0 ? 0 : alfa);
    }
    return y.tamam() ? 0 : 1;
}

// Kalınlığı noktadan noktaya değişen çizgi (fırça mürekkebi): r[j] = j. noktadaki yarıçap. Tek dolgu, tek renk.
int cizgi(unsigned char *px, int w, int h, const double *pts, const double *r, int n, uint32_t rgba, int kapali,
          const double *m) {
    if (n < 1) return 0;
    Yuzey y(px, w, h, m);
    cairo_t *c = y.c;
    int son = kapali ? n : n - 1;
    for (int j = 0; j < son; j++) {
        int k = (j + 1) % n;
        double ax = pts[2 * j], ay = pts[2 * j + 1], bx = pts[2 * k], by = pts[2 * k + 1];
        double dx = bx - ax, dy = by - ay, u = std::hypot(dx, dy);
        if (u < 1e-9) continue;
        double nx = -dy / u, ny = dx / u;
        cairo_new_sub_path(c);
        cairo_move_to(c, ax + nx * r[j], ay + ny * r[j]);
        cairo_line_to(c, bx + nx * r[k], by + ny * r[k]);
        cairo_line_to(c, bx - nx * r[k], by - ny * r[k]);
        cairo_line_to(c, ax - nx * r[j], ay - ny * r[j]);
        cairo_close_path(c);
    }
    for (int j = 0; j < n; j++) {
        if (r[j] <= 0) continue;
        cairo_new_sub_path(c);
        cairo_arc_negative(c, pts[2 * j], pts[2 * j + 1], r[j], 6.283185307179586, 0);  // dörtgenlerle aynı yön: ters sarım örtüşmeyi boşaltır
        cairo_close_path(c);
    }
    renk(c, rgba);
    cairo_fill(c);
    return y.tamam() ? 0 : 1;
}

// Resim yerleştirir. src: sw×sh, B G R A sırası, alfa ile çarpılmış (Cairo ARGB32); alfasiz = 1 ise X yok sayılır.
// m, resmin piksel koordinatını ekrana taşır. yumusak = 1: iki doğrusal örnekleme; 0: en yakın piksel.
int resim(unsigned char *px, int w, int h, unsigned char *src, int sw, int sh, int alfasiz, const double *m, double alfa,
          int yumusak) {
    Yuzey y(px, w, h, m);
    cairo_t *c = y.c;
    cairo_surface_t *s =
        cairo_image_surface_create_for_data(src, alfasiz ? CAIRO_FORMAT_RGB24 : CAIRO_FORMAT_ARGB32, sw, sh, 4 * sw);
    cairo_set_source_surface(c, s, 0, 0);
    cairo_pattern_set_filter(cairo_get_source(c), yumusak ? CAIRO_FILTER_BILINEAR : CAIRO_FILTER_NEAREST);
    cairo_pattern_set_extend(cairo_get_source(c), CAIRO_EXTEND_PAD);
    cairo_rectangle(c, 0, 0, sw, sh);
    cairo_clip(c);
    cairo_paint_with_alpha(c, alfa < 0 ? 0 : alfa > 1 ? 1 : alfa);
    bool iyi = y.tamam() && cairo_surface_status(s) == CAIRO_STATUS_SUCCESS;
    cairo_set_source_rgb(c, 0, 0, 0);      // kaynağı yüzey yok edilmeden bırak
    cairo_surface_destroy(s);
    return iyi ? 0 : 1;
}

}  // extern "C"
