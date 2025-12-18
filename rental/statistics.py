from patterns.observer import Observer
from rental.bookings import Bookings
from rental.rentals import Rentals
from rental.customers import Customers
from rental.company import Company

class BookingStats(Observer):
  def update(self, b: Bookings) -> None:
    print(f'*** STATISTICS ***: Number of Bookings: {len(b.bookings)}')

# TODO Add more observer classes here ...
class BookingAdd(Observer):
  def update(self, b: Bookings) -> None:
    if len(b.bookings)>1: 
      print(f'*** Addition ***: Number of Bookings increased by: {b.bookings[-1]}')
    else:
      print("bookings can't be negative")

class BookingDelete(Observer):
  def update(self, b: Bookings) -> None:
    print(f'*** Deletion ***: Number of Bookings decreased by 1')

class CustomerStats(Observer):
  def update(self, c: Customers) -> None:
    all_customers = c.get()
    if not all_customers:
      print("*** STATISTICS ***: No customers available.")
      return
    # Compute average points
    total_points = sum(customer.points for customer in all_customers)
    av_points = total_points / len(all_customers)   
    # Print statistics
    print(f"*** STATISTICS ***: Average Reward Points per Customer: {av_points:.2f}")


def attachTo(company: Company):
  company.bookings.attach(BookingStats())
  # TODO Register more observer classes here ...
  company.bookings.attach(BookingAdd())
  company.bookings.attach(BookingDelete())
  company.customers.attach(CustomerStats())