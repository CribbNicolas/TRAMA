//! Fixed-capacity circular buffer.

#[derive(Debug, PartialEq, Eq)]
pub enum Error {
    EmptyBuffer,
    FullBuffer,
}

pub struct CircularBuffer<T> {
    data: Vec<Option<T>>,
    start: usize, // index of the oldest element
    len: usize,
}

impl<T> CircularBuffer<T> {
    pub fn new(capacity: usize) -> Self {
        let mut data = Vec::with_capacity(capacity);
        data.resize_with(capacity, || None);
        CircularBuffer { data, start: 0, len: 0 }
    }

    pub fn capacity(&self) -> usize {
        self.data.len()
    }

    pub fn is_full(&self) -> bool {
        self.len == self.capacity()
    }

    pub fn read(&mut self) -> Result<T, Error> {
        if self.len == 0 {
            return Err(Error::EmptyBuffer);
        }
        let value = self.data[self.start].take().expect("slot should be filled");
        self.start = (self.start + 1) % self.capacity();
        self.len -= 1;
        Ok(value)
    }

    pub fn write(&mut self, value: T) -> Result<(), Error> {
        if self.is_full() {
            return Err(Error::FullBuffer);
        }
        let end = (self.start + self.len) % self.capacity();
        self.data[end] = Some(value);
        self.len += 1;
        Ok(())
    }

    pub fn overwrite(&mut self, value: T) {
        if self.capacity() == 0 {
            return;
        }
        if self.is_full() {
            self.data[self.start] = Some(value);
            self.start = (self.start + 1) % self.capacity();
        } else {
            // Cannot fail: the buffer is not full.
            let _ = self.write(value);
        }
    }

    pub fn clear(&mut self) {
        for slot in self.data.iter_mut() {
            *slot = None;
        }
        self.start = 0;
        self.len = 0;
    }
}

pub fn run(capacity: usize, ops: &[(String, i64)]) -> Vec<String> {
    let mut buf = CircularBuffer::new(capacity);
    ops.iter()
        .map(|(name, arg)| match name.as_str() {
            "write" => match buf.write(*arg) {
                Ok(()) => "ok".to_string(),
                Err(_) => "error".to_string(),
            },
            "overwrite" => {
                if capacity == 0 {
                    "error".to_string()
                } else {
                    buf.overwrite(*arg);
                    "ok".to_string()
                }
            }
            "read" => match buf.read() {
                Ok(v) => v.to_string(),
                Err(_) => "error".to_string(),
            },
            "clear" => {
                buf.clear();
                "ok".to_string()
            }
            _ => "error".to_string(),
        })
        .collect()
}
