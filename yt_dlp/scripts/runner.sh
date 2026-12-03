#!/bin/bash

# Give every background job its own process group, so a signal
# sent to -PID reaches yt-dlp and the ffmpeg it starts.
set -m

# PID of the download currently running (empty when nothing runs)
CHILD_PID=""

cancel_handler(){
    echo "Cancelling..."

    if [ ! -z "$CHILD_PID" ]; then
        # negative PID = send the signal to the whole process group
        kill -TERM -- "-$CHILD_PID" 2>/dev/null
        # wait until the processes actually exit
        wait "$CHILD_PID" 2>/dev/null
    fi

    exit 130
}

# React to TERM (sent by the GUI) and INT (Ctrl+C)
trap cancel_handler TERM INT

VENV_PATH="$HOME/.venv"

# ---------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------

check_internet(){
    # إذا لم تكن getent موجودة، لا نستطيع الفحص، فنتجاوزه بدل أن نعلن انقطاع الإنترنت
    if ! command -v getent >/dev/null; then
        return 0
    fi

    if ! getent hosts youtube.com >/dev/null; then
        echo "Error: no internet connection."
        return 1
    fi
    return 0
}

activate_venv(){
    # create if (venv) virtual environment not exist
    if [ ! -d "$VENV_PATH" ];then
        python3 -m venv "$VENV_PATH" || { echo "Error: venv creation failed."; exit 1; }
        echo "venv created."
    fi

    # activate it
    source "$VENV_PATH/bin/activate"
    echo "venv activated"
    echo

}

install_tool(){
    tool="$1"

    if ! command -v "$tool" >/dev/null; then
        echo "$tool is not installed !"
        echo

        command -v apt-get 2>/dev/null && echo "install it with : sudo apt install $tool"
        command -v dnf     2>/dev/null && echo "install it with : sudo dnf install $tool"
        command -v pacman  2>/dev/null && echo "install it with : sudo pacman -S $tool"

        echo "then try again."
        return 1
    fi
    return 0
}

quick_fix(){
    #check if tool installed
    install_tool "python3"
    install_tool "deno"
    install_tool "ffmpeg"

    # run python from .venv
    activate_venv
    
    # install youtube-downloader if not existed
    if ! command -v "yt-dlp" >/dev/null ; then
        echo "yt-dlp not installed !"
        echo "installation starting..."
        echo

        check_internet || exit 1

        pip install "yt-dlp[default]" || { echo "Error: yt-dlp installation failed !" ; exit 1;}
        echo "yt-dlp installed."
    fi
}

python_maintance(){
    # run the command in the background so trap can interrupt the wait
    "$@" &
    CHILD_PID=$!
    wait "$CHILD_PID"
    status=$?
    CHILD_PID=""

    if [ ! "$status" -eq 0 ]; then
        echo "Error: download failed (code $status)."

        # if there is no internet, fixing the environment will not help
        check_internet || exit 1

        echo "trying to fix the environment..."
        quick_fix || exit 1
        echo "Fix applied. Please start the download again."
        echo "Check the link, the quality, and the output folder, then try again."
        exit 1
    fi
}


is_quality_valid(){
    case "$1" in
        144|240|360|480|720|1080)
            return 0 ;;
        *)
            return 1 ;;
    esac
}

video(){

    vlink="$1"
    vpath="$2"
    video_quality="$3"
    echo

    # when video_quality is not valid
    if ! is_quality_valid "$video_quality"; then
        echo "Error: video_quality is not valid !"
        echo "supported relosutions [144|240|360|480|720|1080]"
        exit 1
    fi

    # download as video
    python_maintance yt-dlp \
        -f "bestvideo[height<=$video_quality]+bestaudio/best[height<=$video_quality]" \
        --merge-output-format mp4 \
        -o "$vpath%(title)s.%(ext)s" \
        "$vlink"

}

is_audio_quality_valid(){
    case "$1" in
    20|30|35|45|55|75|100|130|170|190|245) 
        return 0 ;;
    *)  
        return 1 ;;
    esac
}

audio(){
    alink="$1"
    apath="$2"
    audio_quality="$3"
    echo

    #when audio quality is not valid
    if ! is_audio_quality_valid "$audio_quality"; then
        echo "Error: audio-quality is not valid !"
        echo "supported qualities [20|30|35|45|55|75|100|130|170|190|245]"
        exit 1
    fi

    # download as audio
    python_maintance yt-dlp \
        -x --audio-format mp3 \
        --audio-quality "${audio_quality}K" \
        -o "$apath%(title)s.%(ext)s" \
        "$alink"
}






# ---------------------------------------------------------------
# Main code
# ---------------------------------------------------------------





# run python from .venv [virtual environment]
activate_venv

# 1) link
link="$1"
if ! echo "$link" | grep -qE '^https?://'; then
    echo "Error: link is not valid !"
    exit 1
fi

echo

# 2) output folder
output_path="$2"

if [ -z "$output_path" ]; then
    echo "Error: output path is empty."
    exit 1
fi

if [ ! -d "$output_path" ]; then
    echo "Error: output folder does not exist."
    exit 1
fi

if ! echo "$output_path" | grep -q "/$"; then
    echo "Error: path should end with /"
    exit 1
fi

echo

# 3) media type and quality
mediaType="$3"
# 4) quality
quality="$4"


case "$mediaType" in
    1) video "$link" "$output_path" "$quality" ;;
    2) audio "$link" "$output_path" "$quality" ;;
    *) echo "Error: media type is not valid !"; exit 1 ;;
esac    