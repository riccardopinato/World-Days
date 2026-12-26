import 'package:flutter_test/flutter_test.dart';
import 'package:world_days/features/calendar/calendar_cell_geometry.dart';

void main() {
  test('cell width matches seven columns and existing spacing', () {
    expect(calendarCellWidth(338.0), closeTo(44.857142857, 0.00001));
    expect(calendarCellWidth(24.0), 0);
  });
  test('height accommodates full scaled text, gap and marker', () {
    expect(calendarCellExtent(20), 48);
    expect(calendarCellExtent(38), 48);
    expect(calendarCellExtent(73.3), 83);
    expect(calendarCellExtent(100), 109);
  });
}
