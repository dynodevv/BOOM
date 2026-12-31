// Thin SDL2 host shim for BOOM.
//
// Blood owns every game rule, renderer pixel, and sound mix; this file only
// opens a window, blits the 320x200 frame, forwards input, plays queued PCM, and
// keeps a monotonic clock. No game logic lives here.
#include <SDL.h>
#include <stdint.h>
#include <stddef.h>
#include <string.h>

static SDL_Window *g_win;
static SDL_Renderer *g_ren;
static SDL_Texture *g_tex;
static int g_w = 320;
static int g_h = 200;
static int g_mouse_captured = 0;

static SDL_AudioDeviceID g_audio;
static SDL_AudioStream *g_stream;
static int g_audio_ok = 0;
static double g_queue_scale = 1.0;

int boom_sdl_init(uint32_t w, uint32_t h) {
    g_w = (int)w;
    g_h = (int)h;
    SDL_SetHint(SDL_HINT_RENDER_SCALE_QUALITY, "nearest");
    // Classic DOOM presentation: the 320x200 frame fills the whole window,
    // stretched to the window's aspect (4:3 by default), never cropped.
    if (SDL_Init(SDL_INIT_VIDEO | SDL_INIT_AUDIO) != 0) {
        // Audio failure is not fatal; try video alone.
        if (SDL_Init(SDL_INIT_VIDEO) != 0) return -1;
    }
    int win_w = g_w * 3;
    int win_h = g_h * 3 + g_h * 3 / 5; // 320x200 pixels shown at 4:3 (classic DOOM aspect)
    if (g_h == 200) { win_w = 960; win_h = 720; } else { win_w = g_w * 3; win_h = g_h * 3; }
    g_win = SDL_CreateWindow("BOOM - Blood DOOM",
        SDL_WINDOWPOS_CENTERED, SDL_WINDOWPOS_CENTERED,
        win_w, win_h, SDL_WINDOW_SHOWN | SDL_WINDOW_RESIZABLE);
    if (!g_win) return -2;
    g_ren = SDL_CreateRenderer(g_win, -1, SDL_RENDERER_ACCELERATED | SDL_RENDERER_PRESENTVSYNC);
    if (!g_ren) g_ren = SDL_CreateRenderer(g_win, -1, SDL_RENDERER_SOFTWARE);
    if (!g_ren) return -3;
    SDL_RenderSetLogicalSize(g_ren, 0, 0);
    SDL_SetRenderDrawColor(g_ren, 0, 0, 0, 255);
    g_tex = SDL_CreateTexture(g_ren, SDL_PIXELFORMAT_ARGB8888, SDL_TEXTUREACCESS_STREAMING, g_w, g_h);
    if (!g_tex) return -4;
    SDL_ShowCursor(SDL_ENABLE);
    return 0;
}

void boom_sdl_shutdown(void) {
    if (g_mouse_captured) { SDL_SetRelativeMouseMode(SDL_FALSE); g_mouse_captured = 0; }
    if (g_tex) { SDL_DestroyTexture(g_tex); g_tex = NULL; }
    if (g_ren) { SDL_DestroyRenderer(g_ren); g_ren = NULL; }
    if (g_win) { SDL_DestroyWindow(g_win); g_win = NULL; }
    SDL_Quit();
}

int boom_sdl_present(const uint32_t *px, size_t len) {
    // len is the number of u32 pixels.
    if (!g_tex || !g_ren || !px) return -1;
    if (len < (size_t)g_w * (size_t)g_h) return -2;
    SDL_UpdateTexture(g_tex, NULL, px, g_w * 4);
    SDL_RenderClear(g_ren);
    SDL_RenderCopy(g_ren, g_tex, NULL, NULL);
    SDL_RenderPresent(g_ren);
    return 0;
}

// Event kinds written to out[0]:
// 0 none, 1 keydown, 2 keyup, 3 mouse motion, 4 mouse button down, 5 mouse button up, 6 quit.
// out[1] = SDL keycode / mouse button / dx, out[2] = dy or 0, out[3] = modifier flags.
int boom_sdl_next_event(int32_t *out, size_t n) {
    if (n < 4) return 0;
    SDL_Event e;
    while (SDL_PollEvent(&e)) {
        out[1] = 0; out[2] = 0; out[3] = 0;
        switch (e.type) {
            case SDL_QUIT:
                out[0] = 6; return 1;
            case SDL_KEYDOWN:
                out[0] = 1; out[1] = (int32_t)e.key.keysym.sym;
                out[3] = (int32_t)e.key.keysym.mod;
                return 1;
            case SDL_KEYUP:
                out[0] = 2; out[1] = (int32_t)e.key.keysym.sym;
                out[3] = (int32_t)e.key.keysym.mod;
                return 1;
            case SDL_MOUSEMOTION:
                if (g_mouse_captured) {
                    out[0] = 3; out[1] = (int32_t)e.motion.xrel; out[2] = (int32_t)e.motion.yrel;
                    return 1;
                }
                break;
            case SDL_MOUSEBUTTONDOWN:
                out[0] = 4; out[1] = (int32_t)e.button.button; out[2] = (int32_t)e.button.x; out[3] = (int32_t)e.button.y;
                return 1;
            case SDL_MOUSEBUTTONUP:
                out[0] = 5; out[1] = (int32_t)e.button.button;
                return 1;
            case SDL_WINDOWEVENT:
                if (e.window.event == SDL_WINDOWEVENT_FOCUS_LOST && g_mouse_captured) {
                    SDL_SetRelativeMouseMode(SDL_FALSE);
                    g_mouse_captured = 0;
                }
                break;
            default: break;
        }
    }
    out[0] = 0;
    return 0;
}

int boom_sdl_key_down(int32_t key) {
    const Uint8 *ks = SDL_GetKeyboardState(NULL);
    SDL_Keycode kc = (SDL_Keycode)key;
    SDL_Scancode sc = SDL_GetScancodeFromKey(kc);
    if (sc == SDL_SCANCODE_UNKNOWN) return 0;
    return ks[sc] ? 1 : 0;
}

void boom_sdl_set_mouse(int32_t capture) {
    if (capture && !g_mouse_captured) {
        g_mouse_captured = 1;
        SDL_SetRelativeMouseMode(SDL_TRUE);
        SDL_ShowCursor(SDL_DISABLE);
    } else if (!capture && g_mouse_captured) {
        g_mouse_captured = 0;
        SDL_SetRelativeMouseMode(SDL_FALSE);
        SDL_ShowCursor(SDL_ENABLE);
    }
}

uint64_t boom_sdl_ticks(void) { return (uint64_t)SDL_GetTicks64(); }
void boom_sdl_delay(uint32_t ms) { SDL_Delay(ms); }

// Audio: source is 11025 Hz signed 16-bit stereo. SDL converts to the
// device's native format/rate through an SDL_AudioStream so every platform
// (notably Windows WASAPI) gets clean, properly-buffered output.
int boom_sdl_audio_open(uint32_t freq, uint32_t samples) {
    if (g_audio_ok) return 0;
    if (!(SDL_WasInit(SDL_INIT_AUDIO) & SDL_INIT_AUDIO)) {
        if (SDL_InitSubSystem(SDL_INIT_AUDIO) != 0) return -1;
    }
    SDL_AudioSpec want, have;
    SDL_zero(want);
    want.freq = (int)freq;
    want.format = AUDIO_S16SYS;
    want.channels = 2;
    want.samples = (Uint16)(samples ? samples : 512);
    g_audio = SDL_OpenAudioDevice(NULL, 0, &want, &have,
        SDL_AUDIO_ALLOW_FREQUENCY_CHANGE | SDL_AUDIO_ALLOW_CHANNELS_CHANGE |
        SDL_AUDIO_ALLOW_FORMAT_CHANGE);
    if (!g_audio) return -2;
    g_stream = SDL_NewAudioStream(AUDIO_S16SYS, 2, (int)freq,
        have.format, have.channels, have.freq);
    if (!g_stream) { SDL_CloseAudioDevice(g_audio); g_audio = 0; return -3; }
    double src_bps = (double)freq * 2.0 * 2.0;
    double dst_bps = (double)have.freq * (double)have.channels *
        (double)(SDL_AUDIO_BITSIZE(have.format) / 8);
    g_queue_scale = dst_bps > 0.0 ? src_bps / dst_bps : 1.0;
    SDL_PauseAudioDevice(g_audio, 0);
    g_audio_ok = 1;
    return 0;
}

// Blood passes slice lengths as element counts: len_elems is the number of int16 samples.
int boom_sdl_audio_queue(const int16_t *pcm, size_t len_elems) {
    if (!g_audio_ok || !g_stream || !pcm) return -1;
    if (SDL_AudioStreamPut(g_stream, pcm, (int)(len_elems * sizeof(int16_t))) != 0) return -2;
    uint8_t buf[4096];
    for (;;) {
        int avail = SDL_AudioStreamAvailable(g_stream);
        if (avail <= 0) break;
        int want = avail < (int)sizeof(buf) ? avail : (int)sizeof(buf);
        int got = SDL_AudioStreamGet(g_stream, buf, want);
        if (got <= 0) break;
        if (SDL_QueueAudio(g_audio, buf, (Uint32)got) != 0) return -3;
    }
    return 0;
}

uint32_t boom_sdl_audio_queued(void) {
    if (!g_audio_ok) return 0;
    double q = (double)SDL_GetQueuedAudioSize(g_audio) * g_queue_scale;
    if (q <= 0.0) return 0;
    if (q > 4000000000.0) return 4000000000u;
    return (uint32_t)q;
}

void boom_sdl_audio_clear(void) {
    if (g_audio_ok) SDL_ClearQueuedAudio(g_audio);
    if (g_stream) SDL_AudioStreamClear(g_stream);
}

void boom_sdl_audio_close(void) {
    if (g_audio_ok && g_audio) { SDL_PauseAudioDevice(g_audio, 1); SDL_CloseAudioDevice(g_audio); }
    if (g_stream) { SDL_FreeAudioStream(g_stream); g_stream = NULL; }
    g_audio = 0;
    g_audio_ok = 0;
}
