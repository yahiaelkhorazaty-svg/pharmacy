import sqlite3
from datetime import datetime

class PharmacySystem:
    def __init__(self, db_name="pharmacy.db"):
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self.create_tables()

    def create_tables(self):
        # جدول الأدوية
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS medicines (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                barcode TEXT UNIQUE NOT NULL,
                price REAL NOT NULL,
                quantity INTEGER NOT NULL,
                expiry_date TEXT NOT NULL
            )
        ''')
        # جدول المبيعات الرئيسية
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS sales (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                total_amount REAL NOT NULL,
                sale_date TEXT NOT NULL
            )
        ''')
        # جدول تفاصيل المبيعات
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS sale_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sale_id INTEGER,
                medicine_id INTEGER,
                quantity INTEGER,
                price REAL,
                FOREIGN KEY(sale_id) REFERENCES sales(id),
                FOREIGN KEY(medicine_id) REFERENCES medicines(id)
            )
        ''')
        self.conn.commit()

    def add_medicine(self, name, barcode, price, quantity, expiry_date):
        try:
            self.cursor.execute('''
                INSERT INTO medicines (name, barcode, price, quantity, expiry_date)
                VALUES (?, ?, ?, ?, ?)
            ''', (name, barcode, price, quantity, expiry_date))
            self.conn.commit()
            print(f"تم إضافة الدواء ({name}) بنجاح.")
        except sqlite3.IntegrityError:
            print(f"خطأ: الباركود ({barcode}) موجود مسبقاً!")

    def check_inventory(self):
        self.cursor.execute("SELECT * FROM medicines")
        return self.cursor.fetchall()

    def make_sale(self, items):
        total = 0
        sale_items_data = []
        
        for med_id, qty in items:
            self.cursor.execute("SELECT price, quantity, name FROM medicines WHERE id = ?", (med_id,))
            res = self.cursor.fetchone()
            if not res:
                print(f"خطأ: الصنف رقم {med_id} غير موجود.")
                return False
            price, available_qty, name = res
            if available_qty < qty:
                print(f"الكمية غير متاحة للصنف ({name}). المتاح: {available_qty}")
                return False
            total += price * qty
            sale_items_data.append((med_id, qty, price))
        
        date_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.cursor.execute("INSERT INTO sales (total_amount, sale_date) VALUES (?, ?)", (total, date_str))
        sale_id = self.cursor.lastrowid

        for med_id, qty, price in sale_items_data:
            self.cursor.execute('''
                INSERT INTO sale_items (sale_id, medicine_id, quantity, price) 
                VALUES (?, ?, ?, ?)
            ''', (sale_id, med_id, qty, price))
            self.cursor.execute('''
                UPDATE medicines SET quantity = quantity - ? WHERE id = ?
            ''', (qty, med_id))
        
        self.conn.commit()
        print(f"تمت عملية البيع بنجاح! رقم الفاتورة: {sale_id} | الإجمالي: {total:.2f} جنيه")
        return True

    def close(self):
        self.conn.close()

if __name__ == "__main__":
    pharmacy = PharmacySystem()
    pharmacy.add_medicine("Panadol Extra", "6223001234567", 45.0, 100, "2027-12-31")
    pharmacy.add_medicine("Augmentin 1g", "6223007654321", 120.5, 50, "2026-06-30")
    
    print("\n--- محتوى المخزن الحالي ---")
    for med in pharmacy.check_inventory():
        print(f"ID: {med[0]} | الاسم: {med[1]} | السعر: {med[3]} | الكمية: {med[4]} | الصلاحية: {med[5]}")
    
    print("\n--- تنفيذ عملية بيع جديدة ---")
    pharmacy.make_sale([(1, 2), (2, 1)])
    
    print("\n--- محتوى المخزن بعد البيع ---")
    for med in pharmacy.check_inventory():
        print(f"ID: {med[0]} | الاسم: {med[1]} | الكمية المتبقية: {med[4]}")
        
    pharmacy.close()
