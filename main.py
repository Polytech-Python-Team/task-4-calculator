import math


class Calculator:
    def __init__(self):
        self.previous_result = 0
        self.has_previous_result = False

    @staticmethod
    def parse_special_value(s):
        """спец. значений"""
        if s in ["inf", "+inf", "INFINITY"]:
            return float('inf')
        if s in ["-inf", "-INFINITY"]:
            return float('-inf')
        if s in ["nan", "NAN"]:
            return float('nan')
        return None

    @staticmethod
    def get_priority(op):
        """приоритета операций"""
        if op == '^':
            return 3
        if op in ['*', '/']:
            return 2
        if op in ['+', '-']:
            return 1
        return 0

    @staticmethod
    def apply_operation(a, b, op):
        """операции"""
        if op == '+':
            return a + b
        elif op == '-':
            return a - b
        elif op == '*':
            return a * b
        elif op == '/':
            if b == 0:
                if a == 0:
                    return float('nan')
                if a > 0:
                    return float('inf')
                if a < 0:
                    return float('-inf')
            return a / b
        elif op == '^':
            try:
                return math.pow(a, b)
            except:
                return float('nan')
        else:
            return float('nan')

    def process_token(self, token):
        """обработка унарных минусов"""
        if not token:
            return float('nan')

        special_value = self.parse_special_value(token)
        if special_value is not None:
            return special_value

        if token.startswith('-'):
            minus_count = 0
            pos = 0
            while pos < len(token) and token[pos] == '-':
                minus_count += 1
                pos += 1

            num_str = token[pos:]

            special_value = self.parse_special_value(num_str)
            if special_value is not None:
                if math.isinf(special_value):
                    return -special_value if minus_count % 2 == 1 else special_value
                if math.isnan(special_value):
                    return float('nan')

            try:
                num = float(num_str)
                result = num
                if minus_count % 2 == 1:
                    result = -result
                return 0.0 if result == 0 else result
            except ValueError:
                return float('nan')

        try:
            return float(token)
        except ValueError:
            return float('nan')

    @staticmethod
    def is_valid_expression(expression):
        """допустимые символы"""
        if not expression:
            return False

        valid_chars = set("0123456789.+-*/^()_infna")

        for char in expression:
            if char not in valid_chars:
                return False
        return True

    def to_rpn(self, expression):
        """польская нотация"""
        output = []
        operators = []
        token = ""

        i = 0
        while i < len(expression):
            c = expression[i]

            if c.isalpha():
                token += c
                while i + 1 < len(expression) and expression[i + 1].isalpha():
                    i += 1
                    token += expression[i]
                output.append(token)
                token = ""

            elif c.isdigit() or c == '.' or c == '_' or (c == '-' and token and token[-1] == '-'):
                token += c

            elif (c == '-' and (i == 0 or expression[i - 1] == '(' or
                                self.get_priority(expression[i - 1]) > 0)):
                token += c

            else:
                if token:
                    if token == '-' and c == '(':
                        output.append("0")
                        while (operators and operators[-1] != '(' and
                               self.get_priority(operators[-1]) >= self.get_priority('-')):
                            output.append(operators.pop())
                        operators.append('-')
                    else:
                        output.append(token)
                    token = ""


                if c == '(':
                    operators.append(c)
                elif c == ')':
                    while operators and operators[-1] != '(':
                        output.append(operators.pop())
                    if operators:
                        operators.pop()
                elif self.get_priority(c) > 0:
                    while (operators and self.get_priority(operators[-1]) >= self.get_priority(c)):
                        output.append(operators.pop())
                    operators.append(c)

            i += 1

        if token:
            output.append(token)

        while operators:
            output.append(operators.pop())

        return output

    def evaluate_rpn(self, rpn):
        """вычисление в обратной польской нотации"""
        values = []

        for token in rpn:
            if len(token) == 1 and self.get_priority(token[0]) > 0:
                if len(values) < 2:
                    return float('nan')
                b = values.pop()
                a = values.pop()
                values.append(self.apply_operation(a, b, token[0]))
            else:
                if token == '_':
                    if not self.has_previous_result:
                        return float('nan')
                    value = self.previous_result
                else:
                    value = self.process_token(token)
                values.append(value)

        return values[0] if values else float('nan')

    def replace_previous_result(self, expression):
        """'_' -- предыдущий результат"""
        result = expression
        pos = result.find('_')

        while pos != -1:
            if ((pos == 0 or not result[pos - 1].isdigit()) and
                    (pos == len(result) - 1 or not result[pos + 1].isdigit())):
                if self.has_previous_result:
                    replacement = str(self.previous_result)
                    result = result[:pos] + replacement + result[pos + 1:]
                    pos += len(replacement) - 1
                else:
                    raise ValueError("Ошибка: предыдущий результат отсутствует!")
            pos = result.find('_', pos + 1)

        return result

    @staticmethod
    def format_output(value):
        """корректный вывод"""
        if math.isnan(value):
            return "nan"
        if math.isinf(value):
            return "inf" if value > 0 else "-inf"
        if value == 0:
            return "0"

        str_value = str(value)
        if '.' in str_value:
            str_value = str_value.rstrip('0').rstrip('.')
        return str_value

    def calculate_expression(self):
        expression = input("Введите выражение: ").strip()

        if not expression:
            return False

        expression = expression.replace(" ", "")

        if expression == "_":
            if self.has_previous_result:
                print(f"Предыдущий результат: {self.format_output(self.previous_result)}")
            else:
                print("Ошибка: предыдущий результат отсутствует! Сначала выполните вычисление.")
            return True

        if not self.is_valid_expression(expression):
            print("Ошибка: неверное выражение!")
            return True

        try:
            processed_expression = self.replace_previous_result(expression)

            rpn = self.to_rpn(processed_expression)

            result = self.evaluate_rpn(rpn)

            if math.isnan(result):
                print("Ошибка: неверное выражение!")
            else:
                print(f"{expression} = {self.format_output(result)}")
                self.previous_result = result
                self.has_previous_result = True

        except Exception as e:
            print("Ошибка: неверное выражение!")

        return True


def main():
    calc = Calculator()
    print("Калькулятор с поддержкой нескольких операций")
    print("Поддерживаются: +, -, *, /, ^, (), _")
    print("Для выхода нажмите Enter дважды\n")

    empty_count = 0
    while True:
        if not calc.calculate_expression():
            empty_count += 1
            if empty_count >= 2:
                break
        else:
            empty_count = 0
        print()

    print("Программа завершена.")


if __name__ == "__main__":
    main()
