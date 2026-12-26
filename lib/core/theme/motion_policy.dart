/// Respect the system reduce-motion preference for selection feedback only.
/// Null preserves the framework's normal animation duration.
Duration? selectionMotionDuration({
  required bool disableAnimations,
  required bool reduceMotion,
  Duration? normalDuration,
}) => disableAnimations || reduceMotion ? Duration.zero : normalDuration;
