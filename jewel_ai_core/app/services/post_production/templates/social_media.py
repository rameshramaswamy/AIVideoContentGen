from typing import List

class SocialTemplate:
    @staticmethod
    def build_timeline(clips: List[str], audio_url: str, logo_url: str, aspect_ratio: str):
        """
        Constructs the JSON payload for Shotstack.
        Stitches clips sequentially with Crossfades.
        """
        video_tracks = []
        current_time = 0.0
        
        # 1. Video Layer
        for i, clip_url in enumerate(clips):
            clip_length = 4.0 # Assume 4s AI clips, or calculate dynamically
            
            video_asset = {
                "asset": {
                    "type": "video",
                    "src": clip_url
                },
                "start": current_time,
                "length": clip_length,
                "fit": "cover",
                "transition": {
                    "in": "fade",
                    "out": "fade"
                }
            }
            video_tracks.append(video_asset)
            current_time += clip_length # Move timeline cursor

        # 2. Audio Layer (Background Music)
        audio_track = {
            "asset": {
                "type": "audio",
                "src": audio_url,
                "volume": 0.8,
                "effect": "fadeOut"
            },
            "start": 0,
            "length": current_time # Match video duration
        }

        # 3. Branding Layer (Watermark)
        logo_track = []
        if logo_url:
            logo_track.append({
                "asset": {
                    "type": "image",
                    "src": logo_url
                },
                "start": 0,
                "length": current_time,
                "scale": 0.15,
                "position": "topRight",
                "offset": {"x": -0.05, "y": -0.05}
            })

        # 4. Define Output Format
        size = {"width": 1080, "height": 1920} # Default 9:16
        if aspect_ratio == "16:9":
            size = {"width": 1920, "height": 1080}
        elif aspect_ratio == "1:1":
            size = {"width": 1080, "height": 1080}

        # Final Payload
        return {
            "timeline": {
                "soundtrack": audio_track,
                "tracks": [
                    {"clips": logo_track}, # Top Layer
                    {"clips": video_tracks} # Bottom Layer
                ]
            },
            "output": {
                "format": "mp4",
                "resolution": "sd", # HD costs more, start with SD for dev
                "size": size
            }
        }