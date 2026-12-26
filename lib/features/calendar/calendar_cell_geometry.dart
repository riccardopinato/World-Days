import 'dart:math' as math;

// Keep the measurement and rendered day decoration in sync.
const calendarColumnCount = 7;
const calendarCellSpacing = 4.0;
const calendarMinimumCellHeight = 48.0;
const calendarDayGap = 3.0;
const calendarDayDotSize = 6.0;

double calendarCellWidth(double gridWidth) =>
    math.max(0.0, gridWidth - (calendarColumnCount - 1) * calendarCellSpacing) /
    calendarColumnCount;

double calendarCellExtent(double measuredLabelHeight) => math.max(
  calendarMinimumCellHeight,
  measuredLabelHeight.ceilToDouble() + calendarDayGap + calendarDayDotSize,
);
