// Match the six mixer channels used by Modern Snek. Only cache short effects.
export function mixer(context) {
  const effects = new Map();

  async function decode(path) {
    const response = await fetch(path);
    if (!response.ok) throw new Error("Could not load " + path);
    return context.decodeAudioData(await response.arrayBuffer());
  }

  class Channel {
    volume = 1;
    muted = false;
    active = null;

    applyVolume() {
      const item = this.active;
      if (!item || item.fading) return;
      item.volume.gain.value = this.muted ? 0 : this.volume * item.sound.volume;
    }
    set_volume(value) { this.volume = value; this.applyVolume(); }
    pause() { this.muted = true; this.applyVolume(); }
    unpause() { this.muted = false; this.applyVolume(); }
    stop() {
      this.active?.source?.stop();
      this.active = null;
    }
    fadeout(ms) {
      const item = this.active;
      if (!item || item.fading) return;
      if (!item.source || !ms || context.state !== "running") return this.stop();
      item.fading = true;
      const end = context.currentTime + ms / 1000;
      const gain = item.fade.gain;
      gain.cancelScheduledValues(context.currentTime);
      gain.setValueAtTime(gain.value, context.currentTime);
      gain.linearRampToValueAtTime(0, end);
      item.source.stop(end);
    }
    async play(sound, loops = 0, maxTime = 0, fadeMs = 0) {
      // Don't replay old boot effects when the browser unlocks audio.
      if (context.state !== "running" && loops !== -1) return;
      this.stop();
      const item = {sound, volume: context.createGain(), fade: context.createGain()};
      this.active = item;
      this.applyVolume();
      try {
        const path = sound.path;
        if (!path.includes("/music/") && !effects.has(path)) effects.set(path, decode(path));
        const buffer = await (effects.get(path) ?? decode(path));
        if (this.active !== item) return;
        const source = context.createBufferSource();
        item.source = source;
        source.buffer = buffer;
        source.loop = loops === -1;
        source.connect(item.volume).connect(item.fade).connect(context.destination);
        if (fadeMs) {
          item.fade.gain.setValueAtTime(0, context.currentTime);
          item.fade.gain.linearRampToValueAtTime(1, context.currentTime + fadeMs / 1000);
        }
        source.onended = () => { if (this.active === item) this.active = null; };
        source.start();
      } catch (error) {
        effects.delete(sound.path);
        if (this.active === item) this.active = null;
        console.warn(error);
      }
    }
  }

  const channels = Array.from({length: 6}, () => new Channel());
  const Sound = path => ({
    path: path.replace(/^\/game\//, ""),
    volume: 1,
    set_volume(value) { this.volume = value; },
    stop() {
      for (const channel of channels) if (channel.active?.sound === this) channel.stop();
    }
  });
  const music = new Channel();
  return {
    init() {},
    Channel: index => channels[index],
    Sound,
    music: {
      load(path) { this.track = Sound(path); },
      play() { music.play(this.track); }
    }
  };
}
