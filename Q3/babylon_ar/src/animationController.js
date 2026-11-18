export const ACTION_ORDER = ['Neutral', 'Happy', 'Surprised', 'Walk'];
const copy = (value) => value?.clone ? value.clone() : value;

/** Restores only imported animation targets. The AR placement parent is never reset. */
export class AnimationController {
  constructor(animationGroups, onChange = () => {}) {
    const names = animationGroups.map(g => g.name).sort();
    if (JSON.stringify(names) !== JSON.stringify(['Happy', 'Surprised', 'Walk'])) throw new Error(`Expected exactly Happy, Surprised, Walk; received ${names.join(', ')}`);
    this.groups = new Map(animationGroups.map(g => [g.name, g]));
    this.onChange = onChange;
    this.currentAction = 'Neutral';
    this.playing = false;
    this.rest = [];
    this.endObservers = [];
    const seen = new Map();
    for (const group of animationGroups) {
      group.stop();
      if (!group.targetedAnimations.length) throw new Error(`Animation ${group.name} has no targets.`);
      for (const { target, animation } of group.targetedAnimations) {
        if (!target || !animation) throw new Error(`Invalid target in ${group.name}`);
        const path = animation.targetPropertyPath || animation.targetProperty.split('.');
        let owner = target;
        for (const part of path.slice(0, -1)) owner = owner[part];
        const property = path.at(-1);
        if (!seen.has(owner)) seen.set(owner, new Set());
        if (!seen.get(owner).has(property)) {
          seen.get(owner).add(property);
          this.rest.push({ owner, property, value: copy(owner[property]) });
        }
      }
      const observer = group.onAnimationGroupEndObservable.add(() => {
        if (this.currentAction === group.name && group.name !== 'Walk') {
          this.playing = false;
          this.restoreRest();
          this.notify('finished');
          console.info('[Animation] completed', group.name);
        }
      });
      this.endObservers.push([group, observer]);
    }
    this.resetToNeutral();
  }
  restoreRest() {
    for (const { owner, property, value } of this.rest) {
      if (owner[property]?.copyFrom && value != null) owner[property].copyFrom(value);
      else owner[property] = copy(value);
      owner.markAsDirty?.(property);
    }
  }
  notify(reason) { this.onChange({ action: this.currentAction, playing: this.playing, reason }); }
  stopAllActions() {
    for (const group of this.groups.values()) {
      const wasPlaying = group.isPlaying;
      group.stop();
      if (wasPlaying) console.info('[Animation] stopped', group.name);
    }
    this.playing = false;
    this.notify('stopped');
  }
  play(name) {
    if (name === 'Neutral') return this.resetToNeutral();
    const group = this.groups.get(name);
    if (!group) throw new Error(`Unknown animation: ${name}`);
    this.stopAllActions();
    this.restoreRest();
    this.currentAction = name;
    this.playing = true;
    group.start(name === 'Walk', 1, group.from, group.to, false);
    console.info('[Animation] selected', name);
    console.info('[Animation] started', name, { loop: name === 'Walk', targets: group.targetedAnimations.length });
    this.notify('started');
  }
  playHappy() { this.play('Happy'); }
  playSurprised() { this.play('Surprised'); }
  playWalk() { this.play('Walk'); }
  nextAction() { this.play(ACTION_ORDER[(ACTION_ORDER.indexOf(this.currentAction) + 1) % ACTION_ORDER.length]); }
  previousAction() { this.play(ACTION_ORDER[(ACTION_ORDER.indexOf(this.currentAction) + ACTION_ORDER.length - 1) % ACTION_ORDER.length]); }
  resetToNeutral() {
    this.stopAllActions();
    this.restoreRest();
    this.currentAction = 'Neutral';
    console.info('[Animation] selected Neutral');
    this.notify('neutral');
  }
  dispose() {
    this.stopAllActions();
    for (const [group, observer] of this.endObservers) group.onAnimationGroupEndObservable.remove(observer);
  }
}
