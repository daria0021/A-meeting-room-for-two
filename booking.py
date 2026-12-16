class BookingError(Exception):


    def __init__(self, status, code):
        super().__init__(code)
        self.status = status
        self.code = code


class BookingService:


    def __init__(self, rooms):
        self.rooms = set(rooms)
        self.active = {}
        self.used_ids = set()

    def create(self, booking_id, room, start, end):
        if booking_id in self.used_ids:
            raise BookingError(409, "duplicate_id")
        if room not in self.rooms:
            raise BookingError(404, "unknown_room")
        if not 0 <= start < end <= 24:
            raise BookingError(422, "invalid_interval")
        for other_room, other_start, other_end in self.active.values():
            if room == other_room and start < other_end and other_start < end:
                raise BookingError(409, "overlap")
        self.active[booking_id] = (room, start, end)
        self.used_ids.add(booking_id)

    def cancel(self, booking_id):
        if booking_id not in self.active:
            raise BookingError(404, "not_active")
        del self.active[booking_id]

    def active_ids(self):
        return sorted(self.active)
