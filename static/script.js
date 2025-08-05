document.addEventListener('DOMContentLoaded', function () {
    document.querySelectorAll('.js-play-song').forEach(function (button) {
        button.addEventListener('click', function () {
            var songId = this.dataset.songId;
            var audioId = this.dataset.audioId;
            var audioElem = document.getElementById(audioId);

            // Pause other audios
            document.querySelectorAll('audio').forEach(function (audio) {
                if (audio !== audioElem) {
                    audio.pause();
                }
            });

            if (audioElem) {
                audioElem.currentTime = 0;
                audioElem.play();
            }

            // Send play request via AJAX
            fetch('/play_song/' + songId, {
                method: 'POST',
                headers: {
                    'X-Requested-With': 'XMLHttpRequest'
                }
            })
                .then(function (response) {
                    return response.json();
                })
                .then(function (data) {
                    if (data.error) {
                        alert(data.error);
                        return;
                    }
                    // Update the play time next to the song row
                    var playTimeElem = document.querySelector('.play-time[data-song-id="' + songId + '"]');
                    if (playTimeElem) {
                        playTimeElem.textContent = data.new_time + 's';
                    }

                    // Update favorite songs list if provided
                    if (data.favorites) {
                        var favListElem = document.getElementById('favoriteSongsList');
                        if (favListElem) {
                            favListElem.innerHTML = '';
                            data.favorites.forEach(function (song) {
                                var li = document.createElement('li');
                                li.textContent = song.title + ' by ' + song.artist + ' - ' + song.total_duration + 's';
                                favListElem.appendChild(li);
                            });
                        }
                    }
                })
                .catch(function (err) {
                    console.error('Error updating play count:', err);
                });
        });
    });
});

(function() {
  const gameContainer = document.getElementById('memory-game');
  const resetButton = document.getElementById('reset-game');

  // Emoji pairs for cards (8 pairs for 16 cards)
  const emojis = ['🐶','🐱','🦊','🐸','🐵','🐥','🐝','🦄'];

  let cards = [];
  let flippedCards = [];
  let matchedCount = 0;

  function shuffle(array) {
    for(let i = array.length -1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i+1));
      [array[i], array[j]] = [array[j], array[i]];
    }
  }

  function createCards() {
    cards = [];
    const pairEmojis = emojis.concat(emojis); // duplicate pairs
    shuffle(pairEmojis);
    pairEmojis.forEach((emoji, index) => {
      const card = document.createElement('div');
      card.classList.add('memory-card');
      card.dataset.emoji = emoji;
      card.dataset.index = index;
      card.textContent = ''; // hidden initially
      card.addEventListener('click', onCardClick);
      cards.push(card);
    });
  }

  function onCardClick(e) {
    const card = e.currentTarget;
    if (flippedCards.length >= 2 || card.classList.contains('flipped') || card.classList.contains('matched')) {
      return; // ignore invalid clicks
    }
    flipCard(card);

    flippedCards.push(card);

    if (flippedCards.length === 2) {
      checkMatch();
    }
  }

  function flipCard(card) {
    card.textContent = card.dataset.emoji;
    card.classList.add('flipped');
  }

  function unflipCards() {
    flippedCards.forEach(c => {
      c.textContent = '';
      c.classList.remove('flipped');
    });
    flippedCards = [];
  }

  function checkMatch() {
    const [card1, card2] = flippedCards;
    if (card1.dataset.emoji === card2.dataset.emoji) {
      card1.classList.add('matched');
      card2.classList.add('matched');
      flippedCards = [];
      matchedCount += 2;
      if (matchedCount === cards.length) {
        setTimeout(() => alert('🎉 Congratulations! You matched all cards! 🎉'), 300);
      }
    } else {
      setTimeout(() => unflipCards(), 1000);
    }
  }

  function startGame() {
    matchedCount = 0;
    flippedCards = [];
    createCards();
    gameContainer.innerHTML = '';
    cards.forEach(card => gameContainer.appendChild(card));
  }

  resetButton.addEventListener('click', startGame);

  // Initialize the game on page load
  if (gameContainer && resetButton) {
    startGame();
  }
})();

