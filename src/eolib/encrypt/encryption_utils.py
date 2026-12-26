from functools import lru_cache

_FLIP_MSB_TABLE = bytes(value ^ 0x80 if value & 0x7F else value for value in range(256))


def interleave(data: bytearray) -> None:
    """
    Interleaves a sequence of bytes. When encrypting EO data, bytes are "woven" into each other.

    Used when encrypting packets and data files.

    Example:
        >>> interleave([0, 1, 2, 3, 4, 5])
        [0, 5, 1, 4, 2, 3]

    This is an in-place operation.

    Args:
        data (bytearray): The data to interleave.
    """
    middle = (len(data) + 1) // 2
    data[::2], data[1::2] = data[:middle], data[middle:][::-1]


def deinterleave(data: bytearray) -> None:
    """
    Deinterleaves a sequence of bytes. This is the reverse of interleave.

    Used when decrypting packets and data files.

    Example:
        >>> deinterleave([0, 1, 2, 3, 4, 5])
        [0, 2, 4, 5, 3, 1]

    This is an in-place operation.

    Args:
        data (bytearray): The data to deinterleave.
    """
    data[:] = data[::2] + data[1::2][::-1]


def flip_msb(data: bytearray) -> None:
    """
    Flips the most significant bits of each byte in a sequence of bytes.
    (Values 0 and 128 are not flipped.)

    Used when encrypting and decrypting packets.

    Example:
        >>> flip_msb([0, 1, 127, 128, 129, 254, 255])
        [0, 129, 255, 128, 1, 126, 127]

    This is an in-place operation.

    Args:
        data (bytearray): The data to flip most significant bits on.
    """
    data[:] = bytes(data).translate(_FLIP_MSB_TABLE)


def swap_multiples(data: bytearray, multiple: int) -> None:
    """
    Swaps the order of contiguous bytes in a sequence of bytes that are divisible by a given
    multiple value.

    Used when encrypting and decrypting packets and data files.

    Example:
        >>> swap_multiples([10, 21, 27], 3)
        [10, 27, 21]

    This is an in-place operation.

    Args:
        data (bytearray): The data to swap bytes in.
        multiple (int): The multiple value.
    Raises:
        ValueError: If multiple is less than 1.
    """
    if multiple < 0:
        raise ValueError("multiple must be a positive number")

    if multiple == 0:
        return

    # 1 for each byte that is a multiple, 0 for the rest.
    divisible = bytes(data).translate(_divisible_table(multiple))
    start = divisible.find(b"\1\1")

    while start != -1:
        end = divisible.find(b"\0", start)
        if end == -1:
            end = len(data)
        data[start:end] = data[start:end][::-1]
        start = divisible.find(b"\1\1", end)


@lru_cache()
def _divisible_table(multiple: int) -> bytes:
    return bytes(value % multiple == 0 for value in range(256))


__all__ = ['interleave', 'deinterleave', 'flip_msb', 'swap_multiples']
