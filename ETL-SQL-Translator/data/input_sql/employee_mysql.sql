CREATE TABLE employee(
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(50),
  joining_date DATETIME
);

INSERT INTO employee (name, joining_date) VALUES ('Alice', '2020-01-01 09:00:00');
