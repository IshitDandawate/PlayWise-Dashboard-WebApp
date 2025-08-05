from flask import Flask, render_template, request, redirect, url_for, jsonify, flash
from playwise_core.playlist import Playlist
from playwise_core.song import Song
from playwise_core.sort import merge_sort
from playwise_core.stack import PlaybackStack
from playwise_core.bst import RatingBST
from playwise_core.hashmap import SongHashMap
from playwise_core.aggregator import PlaylistAggregator
from flask import session
import heapq

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'

playlist = Playlist()
playback_stack = PlaybackStack()
rating_bst = RatingBST()
song_lookup = SongHashMap()
aggregator = PlaylistAggregator(playlist, playback_stack, rating_bst, song_lookup)

existing_songs_set = set()
favorite_songs_heap = []

SORT_CRITERIA = 'none'  # manual order by default
SORT_REVERSE = False

def update_favorite_heap(song):
    heapq.heappush(favorite_songs_heap, (-song.total_listen_time, song.id))

@app.route('/')
@app.route('/dashboard')
def dashboard():
    global SORT_CRITERIA, SORT_REVERSE
    rating_filter = request.args.get('rating_filter', type=int)
    selected_rating = rating_filter

    if rating_filter and 1 <= rating_filter <= 5:
        songs = rating_bst.search(rating_filter)
        songs = [song.to_dict() for song in songs]
    else:
        songs = playlist.get_songs()

    if SORT_CRITERIA == 'none':
        sorted_songs = songs
    else:
        key_funcs = {
            'title': lambda x: x['title'].lower(),
            'duration': lambda x: x['duration'],
            'added_time': lambda x: x['added_time']
        }
        key_func = key_funcs.get(SORT_CRITERIA)
        if key_func:
            sorted_songs = merge_sort(songs, key_func=key_func, reverse=SORT_REVERSE)
        else:
            sorted_songs = songs

    return render_template('dashboard.html',
                           songs=sorted_songs,
                           current_sort=SORT_CRITERIA,
                           reverse_sort=SORT_REVERSE,
                           selected_rating=selected_rating)

@app.route('/recommendations')
def recommendations():
    songs = playlist.get_songs()
    if not songs:
        flash("No songs to analyze for recommendations.", "info")
        return redirect(url_for('dashboard'))

    # Aggregate total listen time by artist
    artist_plays = {}
    for song in songs:
        artist = song.get('artist')
        plays = song.get('total_played', 0)
        artist_plays[artist] = artist_plays.get(artist, 0) + plays

    if not artist_plays:
        flash("No listening data to base recommendations on.", "info")
        return redirect(url_for('dashboard'))

    max_plays = max(artist_plays.values())
    top_artists = [artist for artist, plays in artist_plays.items() if plays == max_plays]

    # Recommend songs by top artists that are in the playlist now
    recommended_songs = []
    seen_ids = set()
    for artist in top_artists:
        for song in songs:
            if song.get('artist') == artist:
                sid = song.get('id') or (song.get('title') + song.get('artist'))
                if sid not in seen_ids:
                    recommended_songs.append(song)
                    seen_ids.add(sid)

    return render_template('recommendations.html', recommendations=recommended_songs)

@app.route('/memory_game')
def memory_game():
    # Initialize max score in session if not set
    if 'max_score' not in session:
        session['max_score'] = 0
    return render_template('memory_game.html', max_score=session['max_score'])

# API route to update max score during the game
@app.route('/update_score', methods=['POST'])
def update_score():
    from flask import request, jsonify
    data = request.get_json()
    current_score = data.get('score', 0)
    max_score = session.get('max_score', 0)
    if current_score > max_score:
        session['max_score'] = current_score
        max_score = current_score
    return jsonify({'max_score': max_score})

@app.route('/set_sort', methods=['POST'])
def set_sort():
    global SORT_CRITERIA, SORT_REVERSE
    criteria = request.form.get('criteria')
    reverse = request.form.get('reverse')
    if criteria in ['none', 'title', 'duration', 'added_time']:
        SORT_CRITERIA = criteria
    SORT_REVERSE = (reverse == 'true')
    return redirect(url_for('dashboard'))

@app.route('/add_song', methods=['POST'])
def add_song():
    title = request.form['title'].strip()
    artist = request.form['artist'].strip()
    duration = int(request.form['duration'])
    rating = int(request.form['rating'])

    key = f"{title.lower()}|{artist.lower()}"
    if key in existing_songs_set:
        flash("Duplicate song detected (by title and artist). Please add a unique song.", "error")
        return redirect(url_for('dashboard'))

    song = Song(title, artist, duration, rating)
    playlist.add_song(song)
    rating_bst.insert(song)
    song_lookup.add_song(song)
    existing_songs_set.add(key)

    flash(f"Added song: {title} by {artist}", "success")
    return redirect(url_for('dashboard'))

@app.route('/delete_song/<song_id>', methods=['POST'])
def delete_song(song_id):
    song = song_lookup.search_by_id(song_id)
    if not song:
        flash("Song not found", "error")
        return redirect(url_for('dashboard'))

    success = playlist.delete_song_by_song_id(song_id)
    if not success:
        flash("Song not in playlist", "error")
        return redirect(url_for('dashboard'))

    rating_bst.remove(song.rating, song)
    song_lookup.remove_song(song)
    composite_key = f"{song.title.lower()}|{song.artist.lower()}"
    existing_songs_set.discard(composite_key)

    flash(f"Deleted song: {song.title} by {song.artist}", "info")
    return redirect(url_for('dashboard'))

@app.route('/reverse_playlist', methods=['POST'])
def reverse_playlist():
    global SORT_CRITERIA, SORT_REVERSE
    playlist.reverse()
    SORT_CRITERIA = 'none'
    SORT_REVERSE = False
    flash("Playlist reversed. Sorting reset to manual order.", "info")
    return redirect(url_for('dashboard'))

@app.route('/reorder_song', methods=['POST'])
def reorder_song():
    global SORT_CRITERIA, SORT_REVERSE
    try:
        old_index = int(request.form['old_index'])
        new_index = int(request.form['new_index'])
    except (KeyError, ValueError):
        flash("Invalid input for reorder.", "error")
        return redirect(url_for('dashboard'))

    success = playlist.reorder(old_index, new_index)
    if not success:
        flash("Invalid indices for reorder.", "error")
        return redirect(url_for('dashboard'))

    SORT_CRITERIA = 'none'
    SORT_REVERSE = False
    flash(f"Moved song from position {old_index} to {new_index}.", "success")
    return redirect(url_for('dashboard'))

@app.route('/play_song/<song_id>', methods=['POST'])
def play_song(song_id):
    song = song_lookup.search_by_id(song_id)
    if not song:
        if request.is_json or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({"error": "Song not found"}), 404
        else:
            flash("Song not found", "error")
            return redirect(url_for('dashboard'))

    playback_stack.push(song)
    song.total_played = getattr(song, 'total_played', 0) + 10  # increment by 10s
    update_favorite_heap(song)

    if request.is_json or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify({
            "message": f"Played {song.title}",
            "song_id": song.id,
            "new_time": song.total_played
        })
    else:
        flash(f"Playing {song.title} (+10s listen)", "info")
        return redirect(url_for('dashboard'))


@app.route('/undo_playback', methods=['POST'])
def undo_playback():
    song = playback_stack.pop()
    if song:
        current_song_ids = {s['id'] for s in playlist.get_songs()}
        if song.id not in current_song_ids:
            playlist.add_song_to_front(song)
            rating_bst.insert(song)
            song_lookup.add_song(song)
            composite_key = f"{song.title.lower()}|{song.artist.lower()}"
            existing_songs_set.add(composite_key)
            flash(f"Undo last played song: {song.title}", "info")
        else:
            flash(f"Song {song.title} already in playlist. Undo skipped addition.", "warning")
    else:
        flash("No songs in playback history to undo.", "warning")
    return redirect(url_for('dashboard'))

@app.route('/favorite_songs')
def favorite_songs():
    songs = playlist.get_songs()
    sorted_songs = sorted(songs, key=lambda s: s.get('total_listen_time', 0), reverse=True)
    return render_template('favorite_songs.html', songs=sorted_songs)

@app.route('/favorite_songs_data')
def favorite_songs_data():
    songs = playlist.get_songs()
    sorted_songs = sorted(songs, key=lambda s: s.get('total_listen_time', 0), reverse=True)
    return jsonify(sorted_songs)

@app.route('/export_snapshot')
def export_snapshot():
    snapshot = aggregator.export_snapshot()
    return jsonify(snapshot)

'''if __name__ == '__main__':
    app.run(debug=True)
'''