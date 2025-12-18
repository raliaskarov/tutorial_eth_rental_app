import unittest
import datetime as dt
from rental.categories import Category, Categories
from rental.exceptions import RentalException
from rental.company import Company
from rental import controller

class CategoryTests(unittest.TestCase):
  def setUp(self):
    pass

  def test_constructor(self):
    category = Category(1, 'Medium')
    self.assertEqual(category.id, 1, 'incorrect id after construction')
    self.assertEqual(category.name, 'Medium', 'incorrect name after construction')

class CategoriesTests(unittest.TestCase):
  def setUp(self):
    company = Company('Šmertz')
    self.categories = company.categories

  def test_add(self):
    category = self.categories.add('Medium')
    self.assertEqual(category, self.categories.categories[0], "category not added")

  def test_get_empty(self):
    self.assertEqual(self.categories.get(), [], "categories not retrieved")

  def test_get_not_empty(self):
    cat1 = self.categories.add('Small')
    cat2 = self.categories.add('Medium')
    self.assertCountEqual(self.categories.get(), [cat1, cat2], "categories not retrieved")

  def test_delete(self):
    category = self.categories.add('Medium')
    self.categories.add('Small')
    self.categories.delete(category.id)
    self.assertNotIn(category, self.categories.categories, "category not deleted")

  def test_contains(self):
    self.categories.add('Small')
    self.categories.add('Medium')
    self.assertTrue(self.categories.contains('Small'), "category not found")
    self.assertTrue(self.categories.contains('Medium'), "category not found")

  def test_find_by_id(self):
    category = self.categories.add('Medium')
    self.assertEqual(self.categories.find_by_id(category.id), category, "category not found by id")

  def test_find_by_id_exception(self):
    with self.assertRaises(RentalException):
      self.categories.find_by_id(-1)

  def test_find_by_name(self):
    category = self.categories.add('Medium')
    self.assertEqual(self.categories.find_by_name('Medium'), category, "category not found by name")

  def find_by_name_exception(self):
    with self.assertRaises(RentalException):
      self.categories.find_by_name('Large')

class AdditionalBookingsTests(unittest.TestCase):
  def setUp(self):
    company = Company('Šmertz')
    self.category_small = company.categories.add('Small')
    self.car = company.cars.add('D12', self.category_small.id)
    self.customer = company.customers.add('Dandy McDuck')
    self.bookings = company.bookings

  def test_add_category_id(self):
    booking = self.bookings.add(self.customer.id, dt.date(2024, 3, 7), dt.date(2024, 4, 7), category_id=self.category_small.id)
    self.assertEqual(booking, self.bookings.bookings[0], "booking not added")

  def test_add_car_xor_category_exception(self):
    with self.assertRaises(RentalException):
      self.bookings.add(self.customer.id, dt.date(2024, 3, 7), dt.date(2024, 3, 6), car_id=1, category_id=1)
    with self.assertRaises(RentalException):
      self.bookings.add(self.customer.id, dt.date(2024, 3, 7), dt.date(2024, 3, 6))

class AdditionalCarsTests(unittest.TestCase):
  def setUp(self):
    company = Company('Šmertz')
    self.category_small = company.categories.add('Small')
    self.category_medium = company.categories.add('Medium')
    self.cars = company.cars

  def test_find_by_category_id(self):
    car1 = self.cars.add('Bon Voyage', self.category_small.id)
    car2 = self.cars.add('VW Jetta', self.category_medium.id)
    car3 = self.cars.add('D12', self.category_medium.id)
    self.assertCountEqual(self.cars.find_by_category_id(self.category_medium.id), [car2, car3], "car not found by category id")

class AdditionalCompanyTests(unittest.TestCase):
  def setUp(self):
    company = Company('Šmertz')
    
    category_small = company.categories.add('Small')
    category_medium = company.categories.add('Medium')
    
    company.cars.add('D12', category_small.id)
    company.cars.add('VW Jetta', category_medium.id)
    company.cars.add('Bon Voyage', category_medium.id)
    
    company.customers.add('Random House')
    company.customers.add('Mega Corp')
    
    self.company = company

  def test_add_rental_by_car_category_unique(self):
    customer = self.company.customers.get()[1] # Any customer ...
    category = self.company.categories.get()[1] # ... and category would do

    booking = self.company.bookings.add(customer.id, dt.date(2024, 3, 7), dt.date(2024, 3, 14), category_id=category.id)
    controller.setToday(dt.date(2024, 3, 7))
    rental = self.company.rentals.add(booking.id)

    self.assertIn(rental.car, self.company.cars.find_by_category_id(category.id))

  def test_add_rental_by_car_category_2(self):
    customer = self.company.customers.get()[0]
    category = self.company.categories.find_by_name('Medium')

    available_cars_in_category = self.company.cars.find_by_category_id(category.id)

    booking = self.company.bookings.add(customer.id, dt.date(2024, 3, 7), dt.date(2024, 3, 14), category_id=category.id)
    controller.setToday(dt.date(2024, 3, 7))
    rental_1 = self.company.rentals.add(booking.id)

    self.assertIn(rental_1.car, available_cars_in_category)

    booking = self.company.bookings.add(customer.id, dt.date(2024, 3, 6), dt.date(2024, 3, 8), category_id=category.id)
    controller.setToday(dt.date(2024, 3, 6))
    rental_2 = self.company.rentals.add(booking.id)

    available_cars_in_category.remove(rental_1.car)
    self.assertIn(rental_2.car, available_cars_in_category)   

class AdditionalRentalsTests(unittest.TestCase):
  def setUp(self):
    company = Company('Šmertz')
    self.rentals = company.rentals
    self.company = company

  def test_add_exception_no_car(self):
    # Raise RentalException if no car for a specific category is available.
    customer = self.company.customers.add('Random House')
    category = self.company.categories.add('Medium')
    # This should raise an exception since there are no cars in the category
    with self.assertRaises(RentalException) as context:
        self.company.bookings.add(
            customer.id, 
            controller.today, 
            controller.today + dt.timedelta(days=10), 
            category_id=category.id
        )

if __name__ == '__main__':
  unittest.main()
