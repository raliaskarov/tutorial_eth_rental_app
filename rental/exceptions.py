class RentalException(Exception):
  # pass
  def __init__(self, message = "invalid rental period"):
    self.message = message
    super().__init__(self.message)