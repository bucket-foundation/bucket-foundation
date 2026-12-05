import struct

BITRATES = {1: (0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320),
            2: (0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160)}
RATES = {3: (44100, 48000, 32000), 2: (22050, 24000, 16000), 0: (11025, 12000, 8000)}
MIN_SIDE = 200
CAPS = {"image": 500_000, "audio": 2_000_000, "video": 50_000_000}


def mp3_duration_ms(data):
    pos, samples_ms, frames = 0, 0.0, 0
    if data[:3] == b"ID3" and len(data) > 10:
        pos = 10 + sum((b & 0x7F) << s for b, s in zip(data[6:10], (21, 14, 7, 0)))
    while pos + 4 <= len(data) and data[pos:pos + 3] != b"TAG":
        head = struct.unpack(">I", data[pos:pos + 4])[0]
        version, layer = head >> 19 & 3, head >> 17 & 3
        bitrate, rate = head >> 12 & 15, head >> 10 & 3
        if head >> 21 != 0x7FF or version == 1 or layer != 1 or bitrate in (0, 15) or rate == 3:
            return None
        hertz, first = RATES[version][rate], version == 3
        size = (144 if first else 72) * BITRATES[1 if first else 2][bitrate] * 1000 // hertz + (head >> 9 & 1)
        if pos + size > len(data):
            return None
        samples_ms += (1152 if first else 576) * 1000 / hertz
        frames, pos = frames + 1, pos + size
    return round(samples_ms) if frames >= 10 else None


def jpeg_size(data):
    if data[:3] != b"\xff\xd8\xff" or data.rstrip(b"\0")[-2:] != b"\xff\xd9":
        return None
    pos = 2
    while pos + 9 < len(data) and data[pos] == 0xFF:
        kind, length = data[pos + 1], int.from_bytes(data[pos + 2:pos + 4], "big")
        if 0xC0 <= kind <= 0xCF and kind not in (0xC4, 0xC8, 0xCC):
            height, width = struct.unpack(">HH", data[pos + 5:pos + 9])
            return (width, height) if min(width, height) >= MIN_SIDE else None
        if length < 2:
            return None
        pos += 2 + length
    return None


def problems(kind, media_type, data, duration=None):
    if len(data) > CAPS[kind]:
        return [f"{kind} is over its size cap"]
    if kind == "image":
        return [] if media_type == "image/jpeg" and jpeg_size(data) else ["image bytes are not a supported picture"]
    if kind == "audio":
        actual = mp3_duration_ms(data) if media_type == "audio/mpeg" else None
        if actual is None:
            return ["audio bytes are not a supported recording"]
        return [] if duration == actual else ["audio duration differs from its bytes"]
    return ["no check exists for this media kind"]
