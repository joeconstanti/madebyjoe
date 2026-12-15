const video = document.querySelector('.reel__player video');
const play = document.querySelector('.reel__play');

// Keep native controls available without JavaScript and after the first tap.
function showControls() {
  play.hidden = true;
  video.controls = true;
}

if (video.canPlayType('video/mp4') && !video.error) {
  video.controls = false;
  play.hidden = false;
  video.addEventListener('play', showControls, { once: true });
  video.addEventListener('error', showControls, { once: true });
  play.addEventListener('click', () => {
    showControls();
    video.focus({ preventScroll: true });
    video.play().catch(showControls);
  });
}
