# Cache Configuration

The `cache` configuration specifies what data to keep in memory to optimize the performance of the system.

## History

### Block Sections Cache Size

```conf
blockSectionsCacheSize = 12
```

The `blockSectionsCacheSize` setting determines the number of recently used block sections that will be kept in memory. In this configuration, the last 12 block sections are stored.

### Headers Cache Size

```conf
headersCacheSize = 1000
```

The `headersCacheSize` setting specifies the number of recently used headers that will be kept in memory. Here, the last 1000 headers are stored.

### Indexes Cache Size

```conf
indexesCacheSize = 10000
```

The `indexesCacheSize` setting determines the number of recently used indexes that will be kept in memory. In this configuration, the last 10000 indexes are stored.

### Extra Index Cache Size

```conf
ergo.cache.history.extraCacheSize = 1000
```

This cache holds recently used extra indexes. It has no effect when [extra indexing](indexed-node.md) is disabled.

## Network

<a id="invalid-modifiers-bloom-filter-capacity"></a>
<a id="invalid-modifiers-bloom-filter-expiration-rate"></a>

The [v6.0.8 configuration](https://github.com/ergoplatform/ergo/blob/v6.0.8/src/main/resources/application.conf) uses size and expiration settings under `ergo.cache.network`. The old Bloom filter capacity and expiration-rate keys are absent.

### Invalid Modifiers Cache Size

```conf
ergo.cache.network.invalidModifiersCacheSize = 10000
```

This bounds the number of invalid modifiers kept in the network cache.

### Invalid Modifiers Cache Expiration

```conf
ergo.cache.network.invalidModifiersCacheExpiration = 4h
```

The default expiration interval is four hours.

## Mempool

The mempool has a separate cache under `ergo.cache.mempool` with the same defaults.

```conf
ergo.cache.mempool {
  invalidModifiersCacheSize = 10000
  invalidModifiersCacheExpiration = 4h
}
```
