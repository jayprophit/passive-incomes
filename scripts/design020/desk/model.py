"""Shot order is authoritative. All timecodes use whole frames at integer frame rates."""
RATES = (24, 25, 30, 50, 60)


def clean(value, length, required=True):
    if not isinstance(value, str):
        raise ValueError("Expected text")
    value = value.strip()
    if (required and not value) or len(value) > length or any(ord(c)<32 and c!="\n" for c in value):
        raise ValueError("Check text fields and their lengths")
    value.encode("utf-8")
    return value


def timecode(frames, fps):
    total, rem = divmod(frames, fps)
    minutes, seconds = divmod(total, 60)
    return f"{minutes//60:02d}:{minutes%60:02d}:{seconds:02d}:{rem:02d}"


def plan(data):
    if type(data) is not dict or set(data) != {"title","fps","shots"}:
        raise ValueError("Expected a project title, fps and shots")
    fps, shots = data["fps"], data["shots"]
    if type(fps) is not int or fps not in RATES:
        raise ValueError("Choose a supported frame rate")
    if type(shots) is not list or not 1 <= len(shots) <= 120:
        raise ValueError("Use 1 to 120 shots")
    project = {"title": clean(data["title"],80), "fps":fps, "shots":[]}
    frames = done = 0
    timeline = []
    for shot in shots:
        if type(shot) is not dict or set(shot) != {"title","camera","frames","note","cue","done"}:
            raise ValueError("Check the shot fields")
        n = shot["frames"]
        if type(n) is not int or not 1 <= n <= 216000 or type(shot["done"]) is not bool:
            raise ValueError("Use 1 to 216000 whole frames and a completion checkbox")
        project["shots"].append(dict(title=clean(shot["title"],80),camera=clean(shot["camera"],40),
                                    frames=n,note=clean(shot["note"],360,False),
                                    cue=clean(shot["cue"],80,False),done=shot["done"]))
        timeline.append(timecode(frames,fps))
        frames += n
        done += int(shot["done"])
    return dict(project=project,starts=timeline,frames=frames,runtime=timecode(frames,fps),done=done)
